DROP TABLE IF EXISTS shots CASCADE;
DROP TABLE IF EXISTS players CASCADE;
DROP TABLE IF EXISTS matches CASCADE;
DROP TABLE IF EXISTS teams CASCADE;

CREATE TABLE teams (
    team_id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL
);

CREATE TABLE matches (
    match_id INTEGER PRIMARY KEY,
    match_date DATE NOT NULL,
    home_team_id INTEGER NOT NULL,
    away_team_id INTEGER NOT NULL,
    CONSTRAINT fk_matches_home_team_id
        FOREIGN KEY (home_team_id)
        REFERENCES teams(team_id),
    CONSTRAINT fk_matches_away_team_id
        FOREIGN KEY (away_team_id)
        REFERENCES teams(team_id)
);

CREATE TABLE players (
    player_id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    nickname VARCHAR(100),
    display_name VARCHAR(100)
);

CREATE TABLE shots (
    event_id VARCHAR(50) PRIMARY KEY,
    match_id INTEGER NOT NULL,
    player_id INTEGER,
    team_id INTEGER NOT NULL,
    event_minute INTEGER NOT NULL,
    event_second INTEGER NOT NULL,
    x NUMERIC(5, 2),
    y NUMERIC(5, 2),
    xg NUMERIC NOT NULL,
    shot_type VARCHAR(50) NOT NULL,
    outcome VARCHAR(50) NOT NULL,
    body_part VARCHAR(50),
    technique VARCHAR(50),
    pitch_zone VARCHAR(50) NOT NULL,
    goal_zone VARCHAR(50),
    end_x NUMERIC,
    end_y NUMERIC,
    end_z NUMERIC,
    shot_distance NUMERIC(6, 2),
    distance_bucket VARCHAR(20),
    distance_bucket_sort SMALLINT,
    CONSTRAINT fk_shots_match_id
        FOREIGN KEY (match_id)
        REFERENCES matches(match_id),
    CONSTRAINT fk_shots_player_id
        FOREIGN KEY (player_id)
        REFERENCES players(player_id),
    CONSTRAINT fk_shots_team_id
        FOREIGN KEY (team_id)
        REFERENCES teams(team_id)
);