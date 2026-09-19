import pandas as pd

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
            "competition_stage": match["competition_stage"]["name"],
            "stadium": match["stadium"]["name"],
            "referee": match["referee"]["name"]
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
            "name": home_team["home_team_name"],
            "manager_id": home_team["managers"][0]["id"],
            "manager_name": home_team["managers"][0]["name"],
            "manager_nickname": home_team["managers"][0]["nickname"],
        })

        rows.append({
            "team_id": away_team["away_team_id"],
            "name": away_team["away_team_name"],
            "manager_id": away_team["managers"][0]["id"],
            "manager_name": away_team["managers"][0]["name"],
            "manager_nickname": away_team["managers"][0]["nickname"],
        })

    df = pd.DataFrame(rows)
    return df.drop_duplicates(subset=["team_id"]).reset_index(drop=True)

def transform_players(data):
    rows = []

    for match_data in data:
        for lineup in match_data["lineups"]:
            team_id = lineup["team_id"]

            for player in lineup["lineup"]:
                rows.append({
                    "team_id": team_id,
                    "player_id": player["player_id"],
                    "player_name": player["player_name"],
                    "player_nickname": player["player_nickname"],
                    "jersey_number": player["jersey_number"]
                })

    df = pd.DataFrame(rows)
    return df.drop_duplicates(subset=["player_id"]).reset_index(drop=True)

def transform_events(data):
    rows = []

    for match_data in data:
        match_id = match_data["match"]["match_id"]

        for event in match_data["events"]:
            player = event.get("player")
            player_id = player["id"] if player else None

            team = event.get("team")
            team_id = team["id"] if team else None

            location = event.get("location")
            x, y = (location[0], location[1]) if location else (None, None)

            rows.append({
                "match_id": match_id,
                "event_id": event["id"],
                "event_type": event["type"]["name"],
                "player_id": player_id,
                "team_id": team_id,
                "x": x,
                "y": y,
            })

    return pd.DataFrame(rows)
    

if __name__ == "__main__":
    from extract import extract_match_data

    data = extract_match_data()

    print(data[0]["events"][2])

    # print(data[0]["lineups"][0])

    # matches_df = transform_matches(data)
    # print(matches_df.head())
    # print(matches_df.shape)
    # print(matches_df.dtypes)

    # teams_df = transform_teams(data)
    # print(teams_df.to_string())
    # print(teams_df.shape)
    # print(teams_df.dtypes)

    # players_df = transform_players(data)
    # print(players_df.head())
    # print(players_df.shape)
    # print(players_df.dtypes)

    events_df = transform_events(data)
    print(events_df.head(15))
    print(events_df.shape)
    print(events_df.dtypes)