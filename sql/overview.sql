CREATE OR REPLACE VIEW tournament_summary AS
SELECT
    (SELECT COUNT(*) FROM matches) AS total_matches,
    (SELECT COUNT(*) FROM teams) AS total_teams,
    (SELECT COUNT(*) FROM players) AS total_players,
    (SELECT COUNT(*) FROM events) AS total_events,
    (SELECT SUM(home_score + away_score) FROM matches) AS total_goals,
    ROUND(
        (SELECT AVG(home_score + away_score) FROM matches), 
        2
    ) AS goals_per_game;


CREATE OR REPLACE VIEW team_standings AS
WITH match_stats AS (
    SELECT
        home_team_id AS team_id,
        home_score AS goals_for,
        away_score AS goals_against
    FROM matches

    UNION ALL

    SELECT
        away_team_id AS team_id,
        away_score AS goals_for,
        home_score AS goals_against
    FROM matches
)
SELECT
    t.team_id,
    t.name AS team,
    COUNT(*) AS matches_played,
    SUM(CASE WHEN m.goals_for > m.goals_against THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN m.goals_for = m.goals_against THEN 1 ELSE 0 END) AS draws,
    SUM(CASE WHEN m.goals_for < m.goals_against THEN 1 ELSE 0 END) AS losses,
    SUM(m.goals_for) AS goals_for,
    SUM(m.goals_against) AS goals_against,
    SUM(m.goals_for - m.goals_against) AS goal_difference
FROM teams t
JOIN match_stats m
    ON t.team_id = m.team_id
GROUP BY
    t.team_id,
    t.name
ORDER BY
    matches_played DESC,
    goal_difference DESC,
    goals_for DESC