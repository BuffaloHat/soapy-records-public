#!/usr/bin/env python3
"""
SRP: Export marts from DuckDB to Postgres (type-accurate)
- Reads column types from DuckDB information_schema to build correct Postgres DDL
- Preserves DATE, BIGINT, SMALLINT, NUMERIC(p,s), TIMESTAMP, etc.
- Creates schema if missing, drop/recreate tables, bulk loads via COPY
"""

import os
import sys
import io
import re
import duckdb
import psycopg2
import pandas as pd

# -------------------- USER CONFIG --------------------
DUCKDB_PATH   = "/Users/mattkennedy/Projects/srp/srp.duckdb"
DUCKDB_SCHEMA = os.getenv("SRP_DUCKDB_SCHEMA", "main")  # dbt-duckdb default

# Postgres connection (override with env if needed)
PG_HOST = os.getenv("SRP_PG_HOST", "localhost")
PG_PORT = int(os.getenv("SRP_PG_PORT", "5432"))
PG_DB   = os.getenv("SRP_PG_DB",   os.getenv("POSTGRES_DB", "srp"))
PG_USER = os.getenv("SRP_PG_USER", os.getenv("POSTGRES_USER", "srp"))
PG_PW   = os.getenv("SRP_PG_PW",   os.getenv("POSTGRES_PASSWORD", ""))

TARGET_SCHEMA     = os.getenv("SRP_PG_SCHEMA", "analytics")
DROP_AND_RECREATE = True  # drop/create each table before load

# Exact marts from the ERD
EXPLICIT_TABLES = [
    "fct_music_inventory",
    "fct_collection_bittergrape",
    "fct_vinyl_collection",
    "dim_album_master",
    "dim_artists",
    "dim_discogs_stats",
    "dim_genres",
    "dim_images",
    "dim_labels",
]

# Optional: enforce NOT NULL for known key columns (per table)
# Example:
# FORCE_NOT_NULL = {
#   "fct_music_inventory": {"release_id", "artist_id", "label_id", "master_id"},
#   "dim_artists": {"artist_id"},
# }
FORCE_NOT_NULL: dict[str, set[str]] = {}

# -------------------- HELPERS --------------------
def quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'

def connect_duckdb(path: str):
    try:
        con = duckdb.connect(path)
        return con
    except Exception as e:
        print(f"❌ Unable to open DuckDB at {path}: {e}", file=sys.stderr)
        sys.exit(2)

def connect_postgres():
    try:
        conn = psycopg2.connect(
            host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER, password=PG_PW
        )
        conn.autocommit = False
        return conn
    except Exception as e:
        print("❌ Unable to connect to Postgres. Check env/credentials.")
        print(f"   host={PG_HOST} port={PG_PORT} db={PG_DB} user={PG_USER}")
        print(f"   Error: {e}", file=sys.stderr)
        sys.exit(3)

def ensure_schema(cur, schema: str):
    cur.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}";')

def get_duckdb_columns(con: duckdb.DuckDBPyConnection, table: str, schema: str):
    """
    Return columns for (schema, table) with DuckDB types in ordinal order.
    Output: [(column_name, duckdb_type, is_nullable 'YES'/'NO')]
    """
    q = """
    SELECT column_name, data_type, is_nullable, ordinal_position
    FROM information_schema.columns
    WHERE table_schema = ? AND table_name = ?
    ORDER BY ordinal_position
    """
    rows = con.execute(q, [schema, table]).fetchall()
    if not rows:
        # Fall back to any schema if not found (handles rare non-main cases)
        q2 = """
        SELECT column_name, data_type, is_nullable, ordinal_position
        FROM information_schema.columns
        WHERE table_name = ?
        ORDER BY ordinal_position
        """
        rows = con.execute(q2, [table]).fetchall()
    return [(r[0], r[1], r[2]) for r in rows]

def duck_to_pg_type(duck_type: str) -> str:
    """
    Map DuckDB type string -> Postgres type string.
    Focus on DATE, BIGINT, SMALLINT, NUMERIC/DECIMAL(p,s), TIMESTAMP.
    """
    t = duck_type.strip().upper()

    # Exact/simple matches
    exact = {
        "BIGINT": "BIGINT",
        "INTEGER": "INTEGER",
        "INT": "INTEGER",
        "SMALLINT": "SMALLINT",
        "BOOLEAN": "BOOLEAN",
        "DATE": "DATE",
        "TIMESTAMP": "TIMESTAMP",
        "TIMESTAMP WITH TIME ZONE": "TIMESTAMPTZ",
        "REAL": "REAL",
        "DOUBLE": "DOUBLE PRECISION",
        "DOUBLE PRECISION": "DOUBLE PRECISION",
        "VARCHAR": "TEXT",
        "TEXT": "TEXT",
        "FLOAT": "REAL",
        "BLOB": "BYTEA",
    }
    if t in exact:
        return exact[t]

    # DECIMAL / NUMERIC with precision/scale
    m = re.match(r"(DECIMAL|NUMERIC)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", t)
    if m:
        p, s = m.groups()[1], m.groups()[2]
        return f"NUMERIC({p},{s})"

    # Fallback to TEXT
    return "TEXT"

def recreate_table_from_duck_types(cur, schema: str, table: str, columns_meta, force_not_null: set[str] | None = None):
    """
    columns_meta: list of (name, duckdb_type, is_nullable 'YES'/'NO')
    Generates: DROP TABLE + CREATE TABLE with mapped Postgres types and nullability.
    """
    fqtn = f'"{schema}"."{table}"'
    cols_sql = []
    force_not_null = force_not_null or set()
    for name, duck_type, is_nullable in columns_meta:
        pg_type = duck_to_pg_type(duck_type)
        # Respect NOT NULL if DuckDB says NO, or if caller forces certain columns
        not_null = (is_nullable == "NO") or (name in force_not_null)
        null_sql = " NOT NULL" if not_null else ""
        cols_sql.append(f'{quote_ident(name)} {pg_type}{null_sql}')
    cur.execute(f'DROP TABLE IF EXISTS {fqtn};')
    cur.execute(f'CREATE TABLE {fqtn} ({", ".join(cols_sql)});')

def copy_df(cur, schema: str, table: str, df: pd.DataFrame):
    """COPY via in-memory CSV for speed."""
    buf = io.StringIO()
    df.to_csv(buf, index=False, header=False, na_rep="")
    buf.seek(0)
    columns = ", ".join([quote_ident(c) for c in df.columns])
    fqtn = f'"{schema}"."{table}"'
    sql = f'COPY {fqtn} ({columns}) FROM STDIN WITH (FORMAT CSV, DELIMITER \',\', QUOTE \'"\', ESCAPE \'"\');'
    cur.copy_expert(sql, buf)

def load_table(con_duck: duckdb.DuckDBPyConnection, cur_pg, schema: str, table: str):
    print(f"→ Exporting {table} ...")

    # 1) Get column metadata from DuckDB (authoritative types)
    columns_meta = get_duckdb_columns(con_duck, table, DUCKDB_SCHEMA)
    if not columns_meta:
        raise RuntimeError(f"No columns found in DuckDB for table '{table}' (schema '{DUCKDB_SCHEMA}')")

    # 2) Read data frame from DuckDB
    df = con_duck.execute(f"SELECT * FROM {quote_ident(table)}").fetch_df()

    # 3) Create Postgres table using mapped types
    force_not_null = FORCE_NOT_NULL.get(table, set())
    if DROP_AND_RECREATE:
        recreate_table_from_duck_types(cur_pg, schema, table, columns_meta, force_not_null)
    else:
        cur_pg.execute(f'TRUNCATE "{schema}"."{table}";')

    # 4) COPY data
    if not df.empty:
        copy_df(cur_pg, schema, table, df)

    # 5) Verify row count
    cur_pg.execute(f'SELECT COUNT(*) FROM "{schema}"."{table}";')
    count = cur_pg.fetchone()[0]
    print(f"   Loaded {count} rows into {schema}.{table}")

# -------------------- MAIN --------------------
def main():
    print("🔗 Connecting to DuckDB …")
    con_duck = connect_duckdb(DUCKDB_PATH)

    print("🔗 Connecting to Postgres …")
    conn_pg = connect_postgres()
    cur_pg = conn_pg.cursor()

    try:
        ensure_schema(cur_pg, TARGET_SCHEMA)

        for t in EXPLICIT_TABLES:
            load_table(con_duck, cur_pg, TARGET_SCHEMA, t)

        conn_pg.commit()
        print("✅ All marts exported successfully.")

    except Exception as e:
        conn_pg.rollback()
        print(f"❌ Export failed: {e}", file=sys.stderr)
        sys.exit(4)
    finally:
        cur_pg.close()
        conn_pg.close()
        con_duck.close()

if __name__ == "__main__":
    main()
