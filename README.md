# Soapy Records Project (SRP)

## Overview
The Soapy Records Project (SRP) is a local data pipeline that ingests, models, and visualizes music and vinyl data. It combines Discogs music related data (community ratings, release metadata, artist and label info) with a personally maintained Excel catalog (purchase price, condition, etcetera) and combines them into a unified analytical layer for easy-use in a visual dashboard. 

---

## Technical Overview
**An end-to-end ELT pipeline for music and vinyl data — from Discogs API to Metabase dashboards.**

> Combines two data sources (Discogs API + a personally maintained Excel catalog), transforms them through a layered dbt + DuckDB model chain, exports to PostgreSQL, and visualizes the results in containerized Metabase dashboards. Built to demonstrate a complete modern data stack using open-source tools.

---
### → [SRP Technical Reference (PDF)](docs/srp_technical_reference.pdf)
*Full system reference — architecture, component deep-dives, data reference, operations.*

### → [SRP ERD Data Descriptions (PDF)](docs/srp_erd_data_descriptions.pdf)
*Documenting the dbt lineage and column-level definitions for 3 fact tables and six dimension tables.*

### → [Soapy Records Project Dashboard — Screenshots](#screenshots)
*See the Metabase dashboard built on top of this pipeline.*

## What This Project Includes
- End-to-end ELT pipeline from raw API JSON to BI dashboard
- Multi-source ingestion: REST API (OAuth1.0a) + Excel
- Layered dbt modeling: staging → intermediate → dimension and fact marts
- Containerized infrastructure: PostgreSQL + Metabase via Docker Compose
- Pipeline orchestration and monitoring with Prefect

---

## Tool Stack

| Layer | Tool | Purpose |
|-------|------|----------|
| Ingestion | Python (requests, OAuth1.0a) | Discogs API + Excel ingestion |
| Storage | Parquet | Flattened JSON → Parquet |
| Transformation | dbt-core + DuckDB | SQL models for staging → marts |
| Database (Prod) | PostgreSQL | Stores marts for BI |
| Visualization | Metabase | Dockerized BI dashboards |
| Orchestration | Prefect | Local CLI orchestration |
| Version Control | GitHub | Repository for scripts, models, docs |
| Admin / Testing | DBeaver | SQL validation for DuckDB & Postgres |

---

## Architecture

```
 Discogs API + Excel
       │
       ▼
 Python Ingestion Scripts
       │
       ▼
 Parquet Files (data_raw/)
       │
       ▼
 DuckDB ← dbt Models (stg_, int_, dim_, fct_)
       │
       ▼
 PostgreSQL (Docker)
       │
       ▼
 Metabase Dashboards (Docker)
```

---

## Data Model Summary

**Fact Tables**
- `fct_music_inventory` – Canonical Discogs release data  
- `fct_collection_bittergrape` – Personal Discogs collection (user *bittergrape*)  
- `fct_vinyl_collection` – Locally maintained Excel catalog  

**Dimension Tables**
- `dim_album_master` – Canonical albums (master groups)  
- `dim_artists` – Artist names, profiles, and images  
- `dim_labels` – Label metadata and contact info  
- `dim_discogs_stats` – Community stats (ratings, have/want counts)  
- `dim_genres` – Genre and style classifications  
- `dim_images` – Release images and thumbnails  

*(See [srp_erd_data_descriptions.pdf](docs/srp_erd_data_descriptions.pdf) for full schema and lineage graph.)*

---

## Folder Structure

```
srp/
├── dbt_srp/               # dbt project (models, yml, macros)
├── scripts/               # Ingestion + Prefect flow scripts
├── notebooks/             # Utility scripts (dbt docs → PDF)
├── infrastructure/        # Docker / infra configs
│   └── docker-compose.yml # Postgres + Metabase containers
└── docs/                  # Technical reference and ERD
```

---

## Conventions
- Every `.sql` model has its own `.yml` documentation file  
- Naming prefixes:  
  - `stg_` → staging models (raw → cleaned)  
  - `int_` → intermediate joins  
  - `dim_` → dimension marts  
  - `fct_` → fact marts  
- `.gitignore` excludes `venv/`, `*.duckdb`, `*.parquet`, `.env`, logs, and local artifacts  

---

## License
This project is for **personal and educational use only**.  
No redistribution of Discogs data or assets.

---

## Screenshots

### Dashboard — Title Page
![Dashboard Title](docs/screenshots/1_title_shot.png)

<br>

### Dashboard — Collection View
![Collection View](docs/screenshots/2_collection_shot.png)

<br>

### Dashboard — Community Stats
![Community Stats](docs/screenshots/3_community_shot.png)

<br>

### Dashboard — Expensive Hobby View
![Most Expensive Records](docs/screenshots/4_expensive_shot.png)

