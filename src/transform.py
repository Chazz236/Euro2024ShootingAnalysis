import pandas as pd
from extract import extract_match_data


def transform_matches(data):
    rows = []

    for match_data in data:
        match = match_data["match"]

        rows.append({
            "match_id": match["match_id"],
            "match_date": match["match_date"],
            "home_team_id": match["home_team"]["home_team_id"],
            "away_team_id": match["away_team"]["away_team_id"],
            "home_score": match["home_score"],
            "away_score": match["away_score"],
            "competition_stage": match["competition_stage"]["name"]
        })

    return pd.DataFrame(rows)

def transform_teams(data):
    rows = []

    for match_data in data:
        match = match_data["match"]
        home_team = match["home_team"]
        away_team = match["away_team"]

        rows.append({
            "team_id": home_team["home_team_id"],
            "name": home_team["home_team_name"]
        })

        rows.append({
            "team_id": away_team["away_team_id"],
            "name": away_team["away_team_name"]
        })

    df = pd.DataFrame(rows)
    return df.drop_duplicates(subset=["team_id"]).reset_index(drop=True)

def create_display_name(name, nickname):
    if len(name.split())> 2 and pd.notna(nickname):
        name = nickname

    parts = name.split()

    if len(parts) == 1:
        return name

    return f"{parts[0][0]}. {' '.join(parts[1:])}"

def transform_players(data):
    rows = []

    for match_data in data:
        for lineup in match_data["lineups"]:
            team_id = lineup["team_id"]

            for player in lineup["lineup"]:
                rows.append({
                    "player_id": player["player_id"],
                    "team_id": team_id,
                    "name": player["player_name"],
                    "nickname": player["player_nickname"]
                })

    df = pd.DataFrame(rows)

    df["display_name"] = df.apply(
        lambda row: create_display_name(row["name"], row["nickname"]),
        axis=1
    )
    
    return df.drop_duplicates(subset=["player_id"]).reset_index(drop=True)

def transform_events(data):
    rows = []

    for match_data in data:
        match_id = match_data["match"]["match_id"]

        for event in match_data["events"]:
            player = event.get("player")
            player_id = player["id"] if player else None

            location = event.get("location")
            x, y = (location[0], location[1]) if location else (None, None)

            rows.append({
                "match_id": match_id,
                "event_id": event["id"],
                "event_type": event["type"]["name"],
                "event_period": event["period"],
                "event_minute": event["minute"],
                "event_second": event["second"],
                "player_id": player_id,
                "team_id": event["team"]["id"],
                "x": x,
                "y": y,
            })

    return pd.DataFrame(rows)

def calculate_pitch_zone(x, y):
    if x >= 114 and 30 <= y <= 50:
        return "Goal Box"
    if 102 <= x < 114 and 30 <= y <= 50:
        return "Center Above Goal Box"
    if x >= 102 and 18 <= y < 30:
        return "Left Side of Penalty Box"
    if x >= 102 and 50 < y <= 62:
        return "Right Side of Penalty Box"
    if 80 <= x < 102 and 18 <= y <= 62:
        return "Outside the Box"
    return "Far Out"

def transform_shots(data):
    rows = []

    for match_data in data:
        for event in match_data["events"]:
            if event["type"]["name"] == "Shot":
                location = event.get("location")
                x = location[0]
                y = location[1]
                end_location = event["shot"]["end_location"]
                end_x = end_location[0]
                end_y = end_location[1]
                end_z = end_location[2] if len(end_location) > 2 else None
                rows.append({
                    "event_id": event["id"],
                    "key_pass_id": event["shot"].get("key_pass_id"),
                    "xg": event["shot"]["statsbomb_xg"],
                    "shot_type": event["shot"]["type"]["name"],
                    "outcome": event["shot"]["outcome"]["name"],
                    "body_part": event["shot"]["body_part"]["name"],
                    "technique": event["shot"]["technique"]["name"],
                    "end_x": end_x,
                    "end_y": end_y,
                    "end_z": end_z,
                    "pitch_zone": calculate_pitch_zone(x, y)
                })

    return pd.DataFrame(rows)

def transform_match_data(raw_data):
    matches_df = transform_matches(raw_data)
    teams_df = transform_teams(raw_data)
    players_df = transform_players(raw_data)
    events_df = transform_events(raw_data)
    shots_df = transform_shots(raw_data)

    events_df["player_id"] = events_df["player_id"].astype("Int64")

    return {
        "matches": matches_df,
        "teams": teams_df,
        "players": players_df,
        "events": events_df,
        "shots": shots_df
    }


if __name__ == "__main__":
    raw_data = extract_match_data()
    data = transform_match_data(raw_data)
    for name, df in data.items():
        print(f"{name}: {len(df):,} rows")