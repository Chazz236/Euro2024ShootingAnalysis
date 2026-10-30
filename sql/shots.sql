CREATE OR REPLACE VIEW player_xg_goals AS
SELECT
    p.player_id,
    COALESCE(p.player_nickname, p.player_name) AS player_name,
    COALESCE(SUM(s.xg), 0) AS total_xg,
    COUNT(s.event_id) FILTER (WHERE s.outcome = 'Goal') AS goals
FROM players p
INNER JOIN events e
    ON e.player_id = p.player_id
    AND e.event_period BETWEEN 1 AND 4
INNER JOIN shots s
    ON s.event_id = e.event_id
GROUP BY
    p.player_id;