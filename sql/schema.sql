DROP TABLE IF EXISTS events CASCADE;
DROP TABLE IF EXISTS players CASCADE;
DROP TABLE IF EXISTS matches CASCADE;
DROP TABLE IF EXISTS teams CASCADE;

CREATE TABLE teams (
    team_id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    manager_id INTEGER NOT NULL,
    manager_name VARCHAR(150) NOT NULL,
    manager_nickname VARCHAR(150)
);

CREATE TABLE matches (
    match_id INTEGER PRIMARY KEY,
    match_date DATE NOT NULL,
    home_team_id INTEGER NOT NULL,
    away_team_id INTEGER NOT NULL,
    home_score INTEGER NOT NULL,
    away_score INTEGER NOT NULL,
    competition_stage VARCHAR(100) NOT NULL,
    stadium VARCHAR(200) NOT NULL,
    referee VARCHAR(150) NOT NULL,
    CONSTRAINT fk_matches_home_team_id
        FOREIGN KEY (home_team_id)
        REFERENCES teams(team_id),
    CONSTRAINT fk_matches_away_team_id
        FOREIGN KEY (away_team_id)
        REFERENCES teams(team_id)
);

CREATE TABLE players (
    player_id INTEGER PRIMARY KEY,
    team_id INTEGER NOT NULL,
    player_name VARCHAR(150) NOT NULL,
    player_nickname VARCHAR(100),
    jersey_number INTEGER NOT NULL,
    CONSTRAINT fk_players_team_id
        FOREIGN KEY (team_id)
        REFERENCES teams(team_id)
);

CREATE TABLE events (
    event_id VARCHAR(50) PRIMARY KEY,
    match_id INTEGER NOT NULL,
    player_id INTEGER,
    team_id INTEGER NOT NULL,
    event_type VARCHAR(150) NOT NULL,
    event_minute INTEGER NOT NULL,
    event_second INTEGER NOT NULL,
    x DECIMAL(5,2),
    y DECIMAL (5,2),
    CONSTRAINT fk_events_match_id
        FOREIGN KEY (match_id)
        REFERENCES matches(match_id),
    CONSTRAINT fk_events_player_id
        FOREIGN KEY (player_id)
        REFERENCES players(player_id),
    CONSTRAINT fk_events_team_id
        FOREIGN KEY (team_id)
        REFERENCES teams(team_id)
);

CREATE TABLE shots (
    event_id VARCHAR(50) PRIMARY KEY,
    match_id INTEGER NOT NULL,
    player_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    key_pass_id VARCHAR(50),
    xg NUMERIC NOT NULL,
    shot_type VARCHAR(50) NOT NULL,
    outcome VARCHAR(50) NOT NULL,
    body_part VARCHAR(50),
    technique VARCHAR(50),
    x NUMERIC NOT NULL,
    y NUMERIC NOT NULL,
    z NUMERIC,
    CONSTRAINT fk_shots_event_id
        FOREIGN KEY (event_id)
        REFERENCES events(event_id),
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