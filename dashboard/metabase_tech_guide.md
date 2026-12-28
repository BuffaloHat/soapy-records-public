# Soapy Records — Metabase Technical Guide

## Overview

Documents the technical architecture of the Soapy Records Dashboard in Metabase. Use this as a reference for recreation, troubleshooting, or onboarding.

> Metabase is not git-compatible. This document and screenshots in `screenshots/` are the source of truth for dashboard recreation.

---

## Environment

| Item | Detail |
|---|---|
| Metabase | Self-hosted via Docker |
| Database | SRP Production (Postgres, running in Docker) |
| Docker Compose | `infrastructure/docker-compose.yml` |
| Metabase URL | http://localhost:3000 |
| Postgres Port | 5432 |

---

## Database Connection

Metabase connects to the `SRP Production` Postgres database. Tables are the exported dbt marts from DuckDB via `scripts/export_marts_to_postgres.py`, written to the `analytics` schema.

### Tables in SRP Production

| Table | Description |
|---|---|
| `Fct Music Inventory` | Core album metadata — artist, genre, format, cover image |
| `Fct Collection Bittergrape` | Personal collection — date added, user rating |
| `Fct Vinyl Collection` | Purchase data from Excel — price, price otd, original/reissue |
| `Dim Album Master` | Canonical album/master release info |
| `Dim Artists` | Artist dimension |
| `Dim Discogs Stats` | Discogs community data — have/want counts, ratings |
| `Dim Genres` | Genre dimension |
| `Dim Images` | Cover image URIs |
| `Dim Labels` | Label dimension |

### Foreign Key Relationships (configured in Table Metadata)

| From Table | Field | To Table | Field |
|---|---|---|---|
| `Fct Vinyl Collection` | Release ID | `Fct Music Inventory` | Release ID |
| `Fct Collection Bittergrape` | Release ID | `Fct Music Inventory` | Release ID |
| `Dim Discogs Stats` | Release ID | `Fct Music Inventory` | Release ID |
| `Dim Album Master` | Master ID | `Fct Music Inventory` | Master ID |

---

## Base Model v1

The foundation for all dashboard questions/cards. Built in Metabase using the GUI model builder.

**Base table:** `Fct Music Inventory`

**Joins (all left joins on Release ID unless noted):**

| Joined Table | Join Key |
|---|---|
| `Dim Album Master` | Master ID = Master ID |
| `Dim Discogs Stats` | Release ID = Release ID |
| `Fct Collection Bittergrape` | Release ID = Release ID |
| `Fct Vinyl Collection` | Release ID = Release ID |

**Result:** One row per release with all fields available for querying — album metadata, community stats, personal ratings, and purchase data.

### Fields in Base Model v1

| Field | Source Table | Notes |
|---|---|---|
| Release ID | Fct Music Inventory | Primary key |
| Album | Fct Music Inventory | |
| Artist | Fct Music Inventory | |
| Cover Image Uri | Fct Music Inventory | Display as Image in visualization settings |
| Pressing Country | Fct Music Inventory | |
| Media Type | Fct Music Inventory | |
| Media Desc | Fct Music Inventory | |
| Genre | Fct Music Inventory | |
| Release Year | Fct Music Inventory | |
| Disc Count | Fct Music Inventory | |
| Track Count | Fct Music Inventory | |
| Rating Count | Dim Discogs Stats | |
| Rating Average | Dim Discogs Stats | |
| Community Haves | Dim Discogs Stats | |
| Community Wants | Dim Discogs Stats | |
| Date Added | Fct Collection Bittergrape | |
| Rating (1-5) | Fct Collection Bittergrape | User's personal rating |
| Original Reissue | Fct Vinyl Collection | OG = Original, RE = Reissue |
| Price ($) | Fct Vinyl Collection | Purchase price |
| Price Otd ($) | Fct Vinyl Collection | Out the door (includes tax/shipping) |
| Price per Record ($) | Fct Vinyl Collection | Price Otd / Disc Count |

---

## Mascot Image — Soapy

Soapy is hosted on **imgur** — Google Drive blocks external image rendering in Metabase even with public sharing enabled.

**Images:**

| Version | Description | Markdown |
|---|---|---|
| Original | Full size | `![Soapy](https://i.imgur.com/O7JmTuY.jpeg)` |
| Resized | ~40% smaller | `![Soapy](https://i.imgur.com/lvTcJKb.jpeg)` |
| Dashboard Title | Custom title image (white bg) | `![Title](https://i.imgur.com/q3WHPp0.jpeg)` |

**Notes:**
- Use `i.imgur.com` (not `imgur.com`) — the direct image subdomain
- Always append the file extension (`.jpeg`, `.png`) — imgur share URLs without extension will not render
- If imgur gives an album link (`imgur.com/a/XXXXX#IMAGEID`), the image ID is the part after `#` — use that as `i.imgur.com/IMAGEID.jpeg`
- Google Drive was attempted but blocked by Drive's external request policy regardless of sharing settings

---

## Dashboard Structure

### Page 1 — Title ✅

**Purpose:** Landing page with mascot, project description, and collection summary metrics.

**Filter:** None

| Card | Type | Source | Notes |
|---|---|---|---|
| Soapy Mascot | Text card | n/a | `![Soapy](https://i.imgur.com/lvTcJKb.jpeg)` |
| Dashboard Title | Text card | n/a | `![Title](https://i.imgur.com/q3WHPp0.jpeg)` — custom title image on white bg |
| Project Description | Text card | n/a | Text describing SRP as a data engineering/analytics platform for vinyl/Discogs data |
| Vinyl Albums in Collection | Scalar | Base Model v1 | Count of Release ID |
| Total Artists in Collection | Scalar | Base Model v1 | Count distinct of Artist |

---

### Page 2 — Collection ✅

**Purpose:** Browse and explore the vinyl collection by artist.

**Filter:** Artist (dropdown, single select) — drives all cards on this page.

| Card | Question Type | Source | Key Fields |
|---|---|---|---|
| Artist Album Count (Top 20) | Bar chart | Base Model v1 | Artist, Count |
| Genre Collection | Donut chart | Base Model v1 | Genre, Count |
| Artist Album Info | Table | Base Model v1 | Cover Art, Artist, Album, Genre, Pressing Country, Release Year, Disc Count, Track Count |

**Notes:**
- Cover art consolidated into Artist Album Info table — standalone cover card dropped due to image size limitations in free tier
- Artist filter wired to all cards

---

### Page 3 — Community ✅

**Purpose:** Discogs community data — ratings, popularity, and rarity across the collection.

**Filter:** None

| Card | Question Type | Source | Key Fields |
|---|---|---|---|
| Community Ratings (Top 15) | Table | Base Model v1 | Artist, Album — filtered Rating Count ≥ 20, top 15 by Rating Average |
| Most Coveted Records (Top 15) | Row chart | Base Model v1 | Artist & Album (concat custom expression), Rarest Ratio (`[Community Wants] / [Community Haves]`) |
| Most Wanted and Highly Rated Albums | Scatter | Base Model v1 | x: Rarest Ratio, y: Rating Average |

**Notes:**
- Artist & Album dimension is a custom expression: `concat([Artist], " - ", [Album])`
- Rarest Ratio custom expression: `[Community Wants] / [Community Haves]`

---

### Page 4 — Expensive Hobby ✅

**Purpose:** Visual summary of personal purchase data — spending over time, most expensive albums, and artist totals.

**Filter:** None

| Card | Question Type | Source | Key Fields |
|---|---|---|---|
| Most Expensive Albums | Row chart | Base Model v1 | Artist & Album (concat), Sum of Price Otd |
| Most Expensive Single Records | Row chart | Base Model v1 | Artist & Album (concat), Price per Record |
| Vinyl Expenses by Quarter | Bar chart | Base Model v1 | Date Added (Quarter), Sum of Price Otd |
| Album Purchase Info | Table | Base Model v1 | Cover, Artist, Album, Price ($), Price Otd ($) |
| Artist Total Spending | Row chart | Base Model v1 | Artist, Sum of Price Otd |

**Notes:**
- Artist & Album concat expression reused from Community page: `concat([Artist], " - ", [Album])`
- Quarterly Spending uses Date Added grouped by Quarter

---

## Data Refresh

To update Metabase with fresh data, run the full pipeline or targeted steps:

```bash
# Full pipeline
make start

# Targeted: dbt models only + export
cd dbt_srp && dbt run && cd .. && set -a && source .env && set +a && python scripts/export_marts_to_postgres.py
```

Metabase reads from Postgres live — no cache to clear after export.

---

## Open Questions

- [ ] Community scatter — outlier albums can dominate the chart; consider filtering or capping Rarest Ratio
- [ ] Title page — additional scalar metrics (Collection Value, Oldest Record, etc.) if desired
