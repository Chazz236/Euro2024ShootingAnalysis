CREATE OR REPLACE VIEW player_xg_goals AS
SELECT
    p.player_id,
    SUM(s.xg) AS total_xg,
    COUNT(*) FILTER (WHERE s.outcome = 'Goal') AS goals
FROM players p
INNER JOIN events e
    ON e.player_id = p.player_id
    AND e.event_period BETWEEN 1 AND 4
INNER JOIN shots s
    ON s.event_id = e.event_id
GROUP BY
    p.player_id;