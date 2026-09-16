import json

def extract_matches():
    file_path = "data/raw/matches/282.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_lineups(match_id):
    file_path = f"data/raw/lineups/{match_id}.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_events(match_id):
    file_path = f"data/raw/events/{match_id}.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_match_data():
    matches = extract_matches()
    data = []

    for match in matches:
        match_id = match["match_id"]
        lineups = extract_lineups(match_id)
        events = extract_events(match_id)

        match_details = {
            "match": match,
            "lineups": lineups,
            "events": events
        }

        data.append(match_details)

    return data

if __name__ == "__main__":
    data = extract_match_data()
    print("Total number of matches:", len(data))
    for match in data:
        print(f"{match["match"]["home_team"]["home_team_name"]} vs {match["match"]["away_team"]["away_team_name"]}")