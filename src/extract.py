import json

def load_json(folder, file):
    file_path = f"data/raw/{folder}/{file}"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def extract_match_data():
    matches = load_json("matches", "282.json")
    data = []

    for match in matches:
        match_id = match["match_id"]

        match_details = {
            "match": match,
            "lineups": load_json("lineups", f"{match_id}.json"),
            "events": load_json("events", f"{match_id}.json")
        }

        data.append(match_details)

    return data

if __name__ == "__main__":
    data = extract_match_data()
    print("Total number of matches:", len(data))
    for match in data:
        print(f"{match["match"]["home_team"]["home_team_name"]} vs {match["match"]["away_team"]["away_team_name"]}")