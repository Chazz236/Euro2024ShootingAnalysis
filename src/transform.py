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
            "away_team_id": match["away_team"]["away_team_id"]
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
            for player in lineup["lineup"]:
                rows.append({
                    "player_id": player["player_id"],
                    "name": player["player_name"],
                    "nickname": player["player_nickname"]
                })

    df = pd.DataFrame(rows)

    df["display_name"] = df.apply(
        lambda row: create_display_name(row["name"], row["nickname"]),
        axis=1
    )
    
    return df.drop_duplicates(subset=["player_id"]).reset_index(drop=True)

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

def calculate_goal_zone(end_y, end_z):
    if end_z is None:
        return "Off Target"
    if 1.335 <= end_z <= 2.67 and 36 <= end_y < 38.5:
        return "Top Left"
    if 1.335 <= end_z <= 2.67 and 38.5 <= end_y <= 41.5:
        return "Top Center"
    if 1.335 <= end_z <= 2.67 and 41.5 < end_y <= 44:
        return "Top Right"
    if 0 <= end_z < 1.335 and 36 <= end_y < 38.5:
        return "Bottom Left"
    if 0 <= end_z < 1.335 and 38.5 <= end_y <= 41.5:
        return "Bottom Center"
    if 0 <= end_z < 1.335 and 41.5 < end_y <= 44:
        return "Bottom Right"
    return "Off Target"

def calculate_shot_distance(x, y):
    return round(((120 - x) ** 2 + (40 - y) ** 2) ** 0.5, 2)

def calculate_distance_bucket(distance):
    if distance < 6:
        return "0-6 yds", 1
    if distance < 12:
        return "6-12 yds", 2
    if distance < 18:
        return "12-18 yds", 3
    if distance < 24:
        return "18-24 yds", 4
    return "24+ yds", 5

def transform_shots(data):
    rows = []

    for match_data in data:
        match_id = match_data["match"]["match_id"]
        for event in match_data["events"]:
            if event["type"]["name"] != "Shot":
                continue

            shot_type = event["shot"]["type"]["name"]

            if shot_type != "Open Play" or event["period"] == 5:
                continue
            
            player = event.get("player")
            player_id = player["id"]

            location = event.get("location")
            x = location[0]
            y = location[1]

            end_location = event["shot"]["end_location"]
            end_x = end_location[0]
            end_y = end_location[1]
            end_z = end_location[2] if len(end_location) > 2 else None

            shot_distance = calculate_shot_distance(x, y)
            distance_bucket, distance_bucket_sort = calculate_distance_bucket(shot_distance)

            rows.append({
                "event_id": event["id"],
                "match_id": match_id,
                "player_id": player_id,
                "team_id": event["team"]["id"],
                "event_minute": event["minute"],
                "event_second": event["second"],
                "x": x,
                "y": y,
                "xg": event["shot"]["statsbomb_xg"],
                "shot_type": shot_type,
                "outcome": event["shot"]["outcome"]["name"],
                "body_part": event["shot"]["body_part"]["name"],
                "technique": event["shot"]["technique"]["name"],
                "pitch_zone": calculate_pitch_zone(x, y),
                "goal_zone": calculate_goal_zone(end_y, end_z),
                "end_x": end_x,
                "end_y": end_y,
                "end_z": end_z,
                "shot_distance": shot_distance,
                "distance_bucket": distance_bucket,
                "distance_bucket_sort": distance_bucket_sort
            })

    return pd.DataFrame(rows)

def transform_match_data(raw_data):
    matches_df = transform_matches(raw_data)
    teams_df = transform_teams(raw_data)
    players_df = transform_players(raw_data)
    shots_df = transform_shots(raw_data)

    return {
        "matches": matches_df,
        "teams": teams_df,
        "players": players_df,
        "shots": shots_df
    }

if __name__ == "__main__":
    raw_data = extract_match_data()
    data = transform_match_data(raw_data)
    for name, df in data.items():
        types_str = ", ".join(f"{col}: {dtype}" for col, dtype in df.dtypes.items())
        print(f"{name} ({len(df):,} rows) -> {types_str}")