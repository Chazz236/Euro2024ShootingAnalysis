DROP TABLE IF EXISTS shots CASCADE;
DROP TABLE IF EXISTS passes CASCADE;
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
    display_name VARCHAR(100),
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
    event_period INTEGER NOT NULL,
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
    key_pass_id VARCHAR(50),
    xg NUMERIC NOT NULL,
    shot_type VARCHAR(50) NOT NULL,
    outcome VARCHAR(50) NOT NULL,
    body_part VARCHAR(50),
    technique VARCHAR(50),
    end_x NUMERIC NOT NULL,
    end_y NUMERIC NOT NULL,
    end_z NUMERIC,
    CONSTRAINT fk_shots_event_id
        FOREIGN KEY (event_id)
        REFERENCES events(event_id),
    CONSTRAINT fk_shots_key_pass_id
        FOREIGN KEY (key_pass_id)
        REFERENCES events(event_id)
);

CREATE TABLE passes (
    event_id VARCHAR(50) PRIMARY KEY,
    recipient_id INTEGER,
    pass_length NUMERIC NOT NULL,
    end_x NUMERIC NOT NULL,
    end_y NUMERIC NOT NULL,
    body_part VARCHAR(50),
    pass_type VARCHAR(50),
    outcome VARCHAR(50),
    assisted_shot_id VARCHAR(50),
    shot_assist BOOLEAN NOT NULL DEFAULT FALSE,
    goal_assist BOOLEAN NOT NULL DEFAULT FALSE,
    is_cross BOOLEAN NOT NULL DEFAULT FALSE,
    through_ball BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_passes_event_id
        FOREIGN KEY (event_id)
        REFERENCES events(event_id),
    CONSTRAINT fk_passes_recipient_id
        FOREIGN KEY (recipient_id)
        REFERENCES players(player_id),
    CONSTRAINT fk_passes_assisted_shot_id
        FOREIGN KEY (assisted_shot_id)
        REFERENCES events(event_id)
);