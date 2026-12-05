import pandas as pd
from transform import transform_match_data
from extract import extract_match_data

def validate_match_data(data):
    matches = data["matches"]
    teams = data["teams"]
    players = data["players"]
    events = data["events"]
    shots = data["shots"]

    assert len(matches) > 0, "Matches empty"
    assert len(teams) > 0, "Teams empty"
    assert len(players) > 0, "Players empty"
    assert len(events) > 0, "Events empty"
    assert len(shots) > 0, "Shots empty"

    assert matches["match_id"].is_unique, "Duplicate matches exist"
    assert teams["team_id"].is_unique, "Duplicate teams exist"
    assert players["player_id"].is_unique, "Duplicate players exist"
    assert events["event_id"].is_unique, "Duplicate events exist"
    assert shots["event_id"].is_unique, "Duplicate shot events exist"

    assert pd.api.types.is_integer_dtype(matches["match_id"]), "match_id is not integer type"
    assert pd.api.types.is_integer_dtype(teams["team_id"]), "team_id is not integer type"
    assert pd.api.types.is_integer_dtype(players["player_id"]), "player_id is not integer type"

    assert matches["home_team_id"].isin(teams["team_id"]).all(), "Home team id not in teams"
    assert matches["away_team_id"].isin(teams["team_id"]).all(), "Away team id not in teams"
    assert events["match_id"].isin(matches["match_id"]).all(), "Event match id not in matches"

    assert events["team_id"].notna().all(), "Event team_id contains nulls"
    assert events["team_id"].dropna().isin(teams["team_id"]).all(), "Event team id not in teams"
    assert events["player_id"].dropna().isin(players["player_id"]).all(), "Event player id not in players"

    assert events["x"].dropna().between(0, 120.1).all(), "x coordinate out of range (0-120.1)"
    assert events["y"].dropna().between(0, 80).all(), "y coordinate out of range (0-80)"

    assert events["event_minute"].between(0, 127).all(), "Event minute out of range"
    assert events["event_second"].between(0, 59).all(), "Event second out of range"

    assert (matches["home_score"] >= 0).all(), "Negative home score"
    assert (matches["away_score"] >= 0).all(), "Negative away score"

    assert shots["event_id"].isin(events["event_id"]).all(), "Shot event_id not in events"
    assert shots["xg"].between(0, 1).all(), "Shot xg out of range"
    assert shots["end_x"].between(0, 120).all(), "Shot x coordinate out of range"
    assert shots["end_y"].between(0, 80).all(), "Shot y coordinate out of range"

    valid_zones = {
        "Goal Box",
        "Center Above Goal Box",
        "Left Side of Penalty Box",
        "Right Side of Penalty Box",
        "Outside the Box",
        "Far Out",
    }
    assert shots["pitch_zone"].isin(valid_zones).all(), "Unexpected pitch_zone value found"


if __name__ == "__main__":
    raw_data = extract_match_data()
    data = transform_match_data(raw_data)
    validate_match_data(data)

    print("All validation assertions passed")