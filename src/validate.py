import pandas as pd
from transform import transform_match_data
from extract import extract_match_data

def validate_match_data(data):
    matches = data["matches"]
    teams = data["teams"]
    players = data["players"]
    shots = data["shots"]

    assert len(matches) > 0, "Matches empty"
    assert len(teams) > 0, "Teams empty"
    assert len(players) > 0, "Players empty"
    assert len(shots) > 0, "Shots empty"

    assert matches["match_id"].is_unique, "Duplicate matches exist"
    assert teams["team_id"].is_unique, "Duplicate teams exist"
    assert players["player_id"].is_unique, "Duplicate players exist"
    assert shots["event_id"].is_unique, "Duplicate shot events exist"

    assert pd.api.types.is_integer_dtype(matches["match_id"]), "match_id is not integer type"
    assert pd.api.types.is_integer_dtype(teams["team_id"]), "team_id is not integer type"
    assert pd.api.types.is_integer_dtype(players["player_id"]), "player_id is not integer type"

    assert matches["home_team_id"].isin(teams["team_id"]).all(), "Home team id not in teams"
    assert matches["away_team_id"].isin(teams["team_id"]).all(), "Away team id not in teams"

    assert shots["match_id"].isin(matches["match_id"]).all(), "Shot match_id not in matches"
    assert shots["team_id"].notna().all(), "Shot team_id contains nulls"
    assert shots["team_id"].isin(teams["team_id"]).all(), "Shot team_id not in teams"
    assert shots["player_id"].dropna().isin(players["player_id"]).all(), "Shot player_id not in players"

    assert (shots["shot_type"] == "Open Play").all(), "Non-open-play shots found"

    assert shots["x"].dropna().between(0, 120.1).all(), "x coordinate out of range (0-120.1)"
    assert shots["y"].dropna().between(0, 80).all(), "y coordinate out of range (0-80)"

    assert shots["event_minute"].between(0, 127).all(), "Event minute out of range"
    assert shots["event_second"].between(0, 59).all(), "Event second out of range"

    assert shots["xg"].between(0, 1).all(), "Shot xg out of range"
    assert shots["end_x"].dropna().between(0, 120).all(), "Shot end_x coordinate out of range"
    assert shots["end_y"].dropna().between(0, 80).all(), "Shot end_y coordinate out of range"

    valid_pitch_zones = {
        "Goal Box",
        "Center Above Goal Box",
        "Left Side of Penalty Box",
        "Right Side of Penalty Box",
        "Outside the Box",
        "Far Out",
    }
    assert shots["pitch_zone"].isin(valid_pitch_zones).all(), "Unexpected pitch_zone value found"

    valid_goal_zones = {
        "Top Left",
        "Top Center",
        "Top Right",
        "Bottom Left",
        "Bottom Center",
        "Bottom Right",
        "Off Target",
    }
    assert shots["goal_zone"].isin(valid_goal_zones).all(), "Unexpected goal_zone value found"

    assert shots["shot_distance"].notna().all(), "Shot distance contains nulls"
    assert shots["shot_distance"].between(0, 150).all(), "Shot distance out of range"

    valid_distance_buckets = {
        "0-6 yds",
        "6-12 yds",
        "12-18 yds",
        "18-24 yds",
        "24+ yds",
    }
    assert shots["distance_bucket"].isin(valid_distance_buckets).all(), "Unexpected distance_bucket value found"
    assert shots["distance_bucket_sort"].between(1, 5).all(), "distance_bucket_sort out of range (1-5)"


if __name__ == "__main__":
    raw_data = extract_match_data()
    data = transform_match_data(raw_data)
    validate_match_data(data)
    
    print("All validation assertions passed")