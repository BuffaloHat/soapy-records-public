#!/usr/bin/env python3
"""
SRP Orchestration with Prefect 2.x

Runs the full pipeline:
1) Load .env
2) Discogs collection ingestion
3) Discogs full ingestion (masters/releases/labels/artists)
4) JSON → Parquet flattening scripts (5 scripts)
5) Excel → Parquet flattening script
6) dbt run (DuckDB)
7) Export dbt marts → Postgres

Author: SRP
"""

import os
import shlex
import subprocess
from pathlib import Path
from datetime import timedelta

from prefect import flow, task, get_run_logger
from prefect.tasks import task_input_hash

# --- Checking if Prefect Orion Server is running ---
import requests

def check_orion_running():
    """Raise error if Prefect Orion is not running locally."""
    try:
        r = requests.get("http://127.0.0.1:4200/api/health")
        if r.status_code == 200:
            print("✅ Prefect Orion is running")
            return
    except Exception:
        pass
    raise RuntimeError(
        "❌ Prefect Orion is not running on localhost:4200.\n"
        "Please open a new terminal and run: prefect server start"
    )


# --- Configuration ---
SRP_ROOT = Path("/Users/mattkennedy/Projects/srp")
SCRIPTS = SRP_ROOT / "scripts"
DBT_DIR = SRP_ROOT / "dbt_srp"
ENV_PATH = SRP_ROOT / ".env"

# Individual script paths (match your PDF)
PY_COLLECTION = SCRIPTS / "1_discogs_api_collection_bittergrape.py"
PY_FULL_INGEST = SCRIPTS / "2_discogs_api_full_ingestion.py"
PY_RELEASES = SCRIPTS / "3a_discogs_releases_raw.py"
PY_MASTERS  = SCRIPTS / "3b_discogs_masters_raw.py"
PY_ARTISTS  = SCRIPTS / "3c_discogs_artists_raw.py"
PY_LABELS   = SCRIPTS / "3d_discogs_labels_raw.py"
PY_COLLECTION_RAW = SCRIPTS / "3e_discogs_collection_raw.py"
PY_EXCEL_TO_PARQUET = SCRIPTS / "4_excel_to_parquet.py"
PY_EXPORT_PG = SCRIPTS / "export_marts_to_postgres.py"

# --- Utilities ---
def _run(cmd: str, env: dict | None = None, cwd: Path | None = None) -> None:
    """Run a shell command with live output and fail loudly."""
    process = subprocess.Popen(
        shlex.split(cmd),
        cwd=str(cwd) if cwd else None,
        env=env if env else os.environ.copy(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert process.stdout is not None
    for line in process.stdout:
        print(line, end="")
    ret = process.wait()
    if ret != 0:
        raise RuntimeError(f"Command failed ({ret}): {cmd}")

def _load_dotenv(dotenv_path: Path) -> dict:
    """Minimal .env loader (no extra deps)."""
    env = os.environ.copy()
    if not dotenv_path.exists():
        return env
    for raw in dotenv_path.read_text().splitlines():
        if not raw or raw.strip().startswith("#"):
            continue
        if "=" not in raw:
            continue
        k, v = raw.split("=", 1)
        env[k.strip()] = v.strip()
    return env

# --- Tasks ---
@task(retries=2, retry_delay_seconds=60)
def load_env(dotenv_path: Path) -> dict:
    logger = get_run_logger()
    logger.info(f"Loading environment from {dotenv_path}")
    env = _load_dotenv(dotenv_path)
    # Helpful guardrails
    required = [
        "DISCOGS_CONSUMER_KEY",
        "DISCOGS_CONSUMER_SECRET",
        "DISCOGS_ACCESS_TOKEN",
        "DISCOGS_ACCESS_SECRET",
    ]
    missing = [k for k in required if k not in env]
    if missing:
        logger.warning(f"Missing Discogs env vars: {missing}. Update .env before running ingestion.")

    # Backward compatibility for any code still referencing the old keys
    if env.get("DISCOGS_CONSUMER_KEY") and "DISCOGS_KEY" not in env:
        env["DISCOGS_KEY"] = env["DISCOGS_CONSUMER_KEY"]
    if env.get("DISCOGS_CONSUMER_SECRET") and "DISCOGS_SECRET" not in env:
        env["DISCOGS_SECRET"] = env["DISCOGS_CONSUMER_SECRET"]

    return env

@task(retries=2, retry_delay_seconds=60, cache_key_fn=task_input_hash, cache_expiration=timedelta(hours=12))
def ingest_collection(env: dict) -> None:
    _run(f"python {PY_COLLECTION}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def ingest_full(env: dict) -> None:
    _run(f"python {PY_FULL_INGEST}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def flatten_releases(env: dict) -> None:
    _run(f"python {PY_RELEASES}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def flatten_masters(env: dict) -> None:
    _run(f"python {PY_MASTERS}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def flatten_artists(env: dict) -> None:
    _run(f"python {PY_ARTISTS}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def flatten_labels(env: dict) -> None:
    _run(f"python {PY_LABELS}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def flatten_collection(env: dict) -> None:
    _run(f"python {PY_COLLECTION_RAW}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def excel_to_parquet(env: dict) -> None:
    _run(f"python {PY_EXCEL_TO_PARQUET}", env=env, cwd=SRP_ROOT)

@task(retries=2, retry_delay_seconds=60)
def run_dbt(env: dict) -> None:
    # Ensure dbt is available in the venv
    _run("dbt --version", env=env, cwd=DBT_DIR)
    _run("dbt deps", env=env, cwd=DBT_DIR)
    _run("dbt run", env=env, cwd=DBT_DIR)

@task(retries=2, retry_delay_seconds=60)
def export_to_postgres(env: dict, pg_host="localhost", pg_port="5432", pg_db="srp",
                       pg_user="srp", pg_pw="srp") -> None:
    # Set the expected env vars for the export script, without polluting global os.environ
    env_local = env.copy()
    env_local.update({
        "SRP_PG_HOST": pg_host,
        "SRP_PG_PORT": pg_port,
        "SRP_PG_DB": pg_db,
        "SRP_PG_USER": pg_user,
        "SRP_PG_PW": pg_pw,
    })
    _run(f"python {PY_EXPORT_PG}", env=env_local, cwd=SRP_ROOT)

# --- Flow ---
@flow(name="SRP Orchestration")
def srp_flow(
    run_collection: bool = True,
    run_full_ingestion: bool = True,
    run_flatten: bool = True,
    run_dbt_models: bool = True,
    run_pg_export: bool = True,
    # Override Postgres creds if you need
    pg_host: str = "localhost",
    pg_port: str = "5432",
    pg_db: str = "srp",
    pg_user: str = "srp",
    pg_pw: str = "srp",
):
    logger = get_run_logger()
    logger.info("Starting SRP Orchestration Flow")

# --- New: ensure Orion UI is running ---
    check_orion_running()

    env = load_env(ENV_PATH)

    if run_collection:
        ingest_collection(env)

    if run_full_ingestion:
        ingest_full(env)

    if run_flatten:
        # Same order as your PDF
        flatten_releases(env)
        flatten_masters(env)
        flatten_artists(env)
        flatten_labels(env)
        flatten_collection(env)
        excel_to_parquet(env)

    if run_dbt_models:
        run_dbt(env)

    if run_pg_export:
        # Ensure Docker Postgres + Metabase are already up
        export_to_postgres(env, pg_host, pg_port, pg_db, pg_user, pg_pw)

    logger.info("SRP Orchestration completed successfully.")

if __name__ == "__main__":
    # Local ad-hoc run (all steps)
    srp_flow()
