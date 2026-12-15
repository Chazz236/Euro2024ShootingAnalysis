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

Raw shot and goal totals don't show where shots were taken, how they were struck, or what factors influence scoring efficiency. This project transforms StatsBomb open match, lineup, and event data from UEFA Euro 2024 into a normalized PostgreSQL database and a two-page Power BI report focused on **open-play shooting** (excluding penalties, set pieces, and penalty shootouts).

### Key Analytical Questions
* **Shot Origins & Destinations:** Where on the pitch were open-play shots taken, and where inside the goal frame did they end up?
* **Shooting Characteristics:** Which shooting techniques and body parts were used most frequently, and how do shooting patterns vary across players?
* **Spatial & Distance Effectiveness:** How do pitch zone, goal-frame placement, and shot distance (`0–6 yds` to `24+ yds`) relate to conversion rates and average `xG`?
* **Technique & Body-Part Efficiency:** How do conversion rates and average `xG` per shot differ across shooting techniques and body parts?

---

## Dashboard

### Page 1 — Descriptive Analysis (*What happened?*)
- **Pitch & Goal-Frame Shot Maps:** Plots open-play shot origins across the pitch alongside final shot destinations inside the goal frame.
- **KPI Summary & Player Comparisons:** Tracks tournament and player-level shots, goals, expected goals (`xG`), `Goals − xG`, and conversion rate.
- **Shot Breakdowns:** Compares shot frequency across shooting techniques, body parts, and shot outcomes, with a player slicer and shot-level hover tooltips.

| Player Filtered View | Event Hover Tooltip |
| :---: | :---: |
| ![Player Filtered View](assets/screenshots/page1_filtered.png) | ![Event Hover Tooltip](assets/screenshots/page1_tooltip.png) |

### Page 2 — Shooting Effectiveness (*How effective were the shots?*)
- **Pitch-Zone Conversion Map:** Compares shot volume, conversion rate, and average `xG` across pitch zones to identify high-volume, low-conversion areas.
- **Goal-Placement Conversion Map:** Compares conversion rates across goal-frame placement zones based on where shots finish.
- **Shot Distance Analysis:** Compares shot frequency, conversion rate, and average `xG` across distance ranges.
- **Technique & Body-Part Effectiveness:** Compares conversion rates and average `xG` per shot across shooting techniques and body parts.

<p align="center">
    <img src="assets/screenshots/page2.png" alt="Shooting Effectiveness Overview">
</p>

| Player Filtered View | Zone Hover Tooltip |
| :---: | :---: |
| ![Page 2 Filtered View](assets/screenshots/page2_filtered.png) | ![Page 2 Zone Hover Tooltip](assets/screenshots/page2_tooltip.png) |

---

## Pipeline & Architecture

The pipeline runs a full-refresh ETL workflow from local StatsBomb JSON files into PostgreSQL:

```mermaid
flowchart LR
    A[StatsBomb JSON<br/>matches, lineups, events] --> B[extract.py]
    B --> C[transform.py<br/>Normalize & Feature Eng.]
    C --> D[validate.py<br/>Integrity & Bounds]
    D --> E[load.py<br/>Drop/Recreate Schema]
    E --> F[(PostgreSQL)]
    F --> G[Power BI<br/>DAX & Report]
```

1. **Extract (`src/extract.py`):** Loads match metadata from `data/raw/matches/282.json` along with matching lineup and event JSON files for each game.
2. **Transform (`src/transform.py`):** Normalizes `teams`, `matches`, `players`, and `shots` DataFrames, formats player display names (using nicknames when available for multi-word names), filters to open-play shots, calculates shot distance and distance buckets, and assigns pitch and goal zones.
3. **Validate (`src/validate.py`):** Checks non-empty tables, primary-key uniqueness, integer IDs, foreign keys, coordinate and match-time bounds, `0 <= xg <= 1`, and valid pitch zones, goal zones, and distance buckets.
4. **Load & Run (`src/load.py`, `src/main.py`):** Creates a fresh database schema by dropping and recreating existing tables, then loads the four DataFrames into PostgreSQL in foreign-key order.

---

## Database Schema

<details>
<summary><strong>View Database Schema (ER Diagram)</strong></summary>

```mermaid
erDiagram
    TEAMS ||--o{ MATCHES : "home team"
    TEAMS ||--o{ MATCHES : "away team"
    MATCHES ||--o{ SHOTS : contains
    PLAYERS ||--o{ SHOTS : takes
    TEAMS ||--o{ SHOTS : records

    TEAMS {
        int team_id PK
        varchar name
    }

    MATCHES {
        int match_id PK
        date match_date
        int home_team_id FK
        int away_team_id FK
    }

    PLAYERS {
        int player_id PK
        varchar name
        varchar nickname
        varchar display_name
    }

    SHOTS {
        varchar event_id PK
        int match_id FK
        int player_id FK
        int team_id FK
        int event_minute
        int event_second
        numeric x
        numeric y
        numeric xg
        varchar shot_type
        varchar outcome
        varchar body_part
        varchar technique
        varchar pitch_zone
        varchar goal_zone
        numeric end_x
        numeric end_y
        numeric end_z
        numeric shot_distance
        varchar distance_bucket
        smallint distance_bucket_sort
    }
```

</details>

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
│   └── schema.sql             # PostgreSQL table and foreign-key definitions
├── src/
│   ├── extract.py             # Extract match, lineup, and event JSON data
│   ├── transform.py           # Normalize data, filter open-play shots, and compute zones/distances
│   ├── validate.py            # Integrity, range, and label checks
│   ├── load.py                # Schema creation and PostgreSQL load
│   └── main.py                # End-to-end pipeline runner
├── .env.example               # Database connection template
├── requirements.txt           # Python dependencies
└── README.md
```

---

## Getting Started

### Prerequisites
- Python with packages in `requirements.txt` (`pandas`, `SQLAlchemy`, `psycopg2-binary`, `python-dotenv`)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or a local PostgreSQL server)
- [Power BI Desktop](https://powerbi.microsoft.com/desktop/)

### Setup & Run

```bash
# 1. Clone the repository
git clone https://github.com/Chazz236/Euro2024ShootingAnalysis.git
cd Euro2024ShootingAnalysis

# 2. Place StatsBomb Open Data files under data/raw/
# Required: data/raw/matches/282.json plus matching lineups/ and events/ JSON files

# 3. Create your .env file (use `copy` instead of `cp` on Windows CMD)
cp .env.example .env

# 4. Install dependencies
pip install -r requirements.txt

# 5. Start PostgreSQL in Docker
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
