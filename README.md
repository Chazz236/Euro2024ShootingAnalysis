<div align="center">

# EURO 2024 Shooting Analysis

**Exploring open-play shooting patterns, shot quality, and finishing effectiveness across UEFA Euro 2024.**

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-3.0.5-150458?style=flat&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.1.0-D71F00?style=flat&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=flat&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)

![EURO 2024 Shooting Analysis Dashboard](assets/screenshots/page1.png)

</div>

## Overview

Raw shot and goal totals don't show where chances came from, how they were struck, or how well a player finished relative to chance quality. **EURO 2024 Shooting Analysis** turns StatsBomb open match, lineup, and event data from UEFA Euro 2024 into a normalized PostgreSQL database and an interactive Power BI report built to answer specific questions around **open-play shooting**.

In Power BI, the report is filtered to **open-play shots** (`shot_type = Open Play`), excluding set pieces such as penalties, direct free kicks, and corners to evaluate repeatable open-play chance creation and finishing.

---

## Dashboard

### Analytical Questions Addressed
1. **Where did players take their shots?** — Distribution of open-play attempts across the pitch and high-volume shooting areas.
2. **How did players differ in their shooting performance?** — Player-level comparisons across total shots, goals, expected goals (`xG`), `Goals − xG`, and conversion rate.
3. **Which shooting techniques and body parts were used?** — Shot distributions across shooting techniques (`Normal`, `Volley`, `Half Volley`, etc.) and body parts (`Right Foot`, `Left Foot`, `Head`, `Other`).
4. **Where did shots end up?** — Distribution of shot destinations inside the goal frame alongside outcome breakdowns (`Goal`, `Saved`, `Blocked`, `Off T`, `Post`).

### Visuals & Features
- **Pitch Shot-Location Scatterplot:** Maps shot origins across the pitch with custom event tooltips.
- **Goal-Line Shot-Distribution Scatterplot:** Plots final shot end coordinates inside the goal frame (`end_y`, `end_z`).
- **Tournament & Player KPI Cards:** Tracks total open-play shots, goals, expected goals (`xG`), `Goals − xG`, and conversion rate using DAX measures.
- **Breakdowns:** Shot-technique bar chart, shot-outcome bar chart, and shot-distribution by body-part pie chart.
- **Interactive Player Slicer & Hover Tooltips:** Filter all visuals and KPI cards by individual player and inspect event-level shot context on hover.

| Player Filtered View | Event Hover Tooltip |
| :---: | :---: |
| ![Player Filtered View](assets/screenshots/page1_filtered.png) | ![Event Hover Tooltip](assets/screenshots/page1_tooltip.png) |

---

## Pipeline & Architecture

The pipeline is designed as a full-refresh ETL workflow for the UEFA Euro 2024 dataset. It processes the tournament data, validates the resulting datasets, and loads them into PostgreSQL. On subsequent runs, existing tables are dropped and recreated before loading to provide a clean database state.

```mermaid
flowchart TD
    M[src/main.py<br/>Pipeline Orchestrator] -.-> B
    M -.-> C
    M -.-> D
    M -.-> G

    A[StatsBomb Open Data<br/>matches/282.json, lineups, events] --> B[src/extract.py]
    B --> C[src/transform.py<br/>5 DataFrames]
    C --> D[src/validate.py<br/>Assertions & Range Checks]
    D --> G[src/load.py<br/>Schema & Load]
    G --> E[(PostgreSQL)]
    E --> F[powerbi/*.pbix<br/>Open-Play Filter, DAX & Visuals]
```

1. **Extract (`src/extract.py`):** Reads `data/raw/matches/282.json` and loads the matching `data/raw/lineups/<match_id>.json` and `data/raw/events/<match_id>.json` files for each fixture.
2. **Transform (`src/transform.py`):** Normalizes raw JSON payloads into five relational DataFrames (`teams`, `matches`, `players`, `events`, `shots`), formats player `display_name` values, and filters `Shot` events into `shots` with `key_pass_id`, `xg`, shot attributes, and `end_x`/`end_y`/`end_z` coordinates.
3. **Validate (`src/validate.py`):** Runs assertions for non-empty tables, primary-key uniqueness, integer IDs, foreign-key integrity, pitch and match-time bounds, non-negative scores, and `0 <= xg <= 1`.
4. **Load (`src/load.py` & `src/main.py`):** Drops and recreates tables from `sql/schema.sql` and loads DataFrames in foreign-key order (`teams`, `matches`, `players`, `events`, `shots`) via SQLAlchemy.

---

## Database Schema

```mermaid
erDiagram
    TEAMS ||--o{ MATCHES : "home team"
    TEAMS ||--o{ MATCHES : "away team"
    TEAMS ||--o{ PLAYERS : has
    MATCHES ||--o{ EVENTS : contains
    PLAYERS ||--o{ EVENTS : performs
    TEAMS ||--o{ EVENTS : performs
    EVENTS ||--o| SHOTS : "shot details"
    EVENTS ||--o| SHOTS : "key pass"

    TEAMS {
        int team_id PK
        varchar name
    }

    MATCHES {
        int match_id PK
        date match_date
        int home_team_id FK
        int away_team_id FK
        int home_score
        int away_score
        varchar competition_stage
    }

    PLAYERS {
        int player_id PK
        int team_id FK
        varchar name
        varchar nickname
        varchar display_name
    }

    EVENTS {
        varchar event_id PK
        int match_id FK
        int player_id FK
        int team_id FK
        varchar event_type
        int event_period
        int event_minute
        int event_second
        decimal x
        decimal y
    }

    SHOTS {
        varchar event_id PK
        varchar key_pass_id FK
        numeric xg
        varchar shot_type
        varchar outcome
        varchar body_part
        varchar technique
        numeric end_x
        numeric end_y
        numeric end_z
    }
```

---

## Project Structure

```text
Euro2024ShootingAnalysis/
├── assets/
│   ├── backgrounds/           # Pitch and goal frame visual backgrounds
│   └── screenshots/           # Dashboard screenshots
├── data/
│   └── raw/
│       ├── matches/282.json
│       ├── lineups/           # <match_id>.json
│       └── events/            # <match_id>.json
├── powerbi/                   # Power BI (.pbix) report
├── sql/
│   └── schema.sql             # PostgreSQL table and FK definitions
├── src/
│   ├── extract.py             # Extract match, lineup, and event JSON data
│   ├── transform.py           # Normalize JSON into relational DataFrames
│   ├── validate.py            # Data integrity and range validation
│   ├── load.py                # PostgreSQL schema creation and data loading
│   └── main.py                # ETL pipeline entry point
├── .env.example               # Database connection template
├── requirements.txt           # Python dependencies
└── README.md
```

---

## Getting Started

### Prerequisites
- Python with dependencies in `requirements.txt` (`pandas==3.0.5`, `SQLAlchemy==2.1.0`, `psycopg2-binary==2.9.13`, `python-dotenv==1.2.3`)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or a local PostgreSQL instance)
- [Power BI Desktop](https://powerbi.microsoft.com/desktop/)

### Setup & Run

```bash
# 1. Clone the repository
git clone https://github.com/Chazz236/Euro2024ShootingAnalysis.git
cd Euro2024ShootingAnalysis

# 2. Place StatsBomb Open Data files under data/raw/
# Required: data/raw/matches/282.json plus matching lineups/ and events/ JSON files

# 3. Configure environment variables (use `copy` instead of `cp` on Windows CMD)
cp .env.example .env

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Start a PostgreSQL container
docker run -d --name euro2024-pg \
  -e POSTGRES_USER=your_db_user \
  -e POSTGRES_PASSWORD=your_db_password \
  -e POSTGRES_DB=euro2024analytics \
  -p 5432:5432 \
  postgres

# 6. Run the ETL pipeline
python src/main.py
```

### Open the Report

1. Open the `.pbix` file in `powerbi/` using **Power BI Desktop**.
2. Update the PostgreSQL connection settings if prompted (`localhost:5432`, database `euro2024analytics`) and refresh the dataset.

---

## Data Source

- [StatsBomb Open Data](https://github.com/statsbomb/open-data) — UEFA Euro 2024 match, lineup, and event records, used under StatsBomb's open-data attribution terms.
