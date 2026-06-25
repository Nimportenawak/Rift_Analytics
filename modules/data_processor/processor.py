import json
import os


class RiotDataProcessor:
    def __init__(self, base_dir: str = "data_raw") -> None:
        self.matches_dir = f"{base_dir}/matches"
        self.timelines_dir = f"{base_dir}/timelines"

    def load_match_json(self, match_id: str) -> dict | None:
        file_path = f"{self.matches_dir}/{match_id}.json"
        if not os.path.exists(file_path):
            print(f"Error: The file {file_path} does not exist!")
            return None
        with open(file_path, "r") as f:
            return json.load(f)

    def load_timeline_json(self, match_id: str) -> dict | None:
        file_path = f"{self.timelines_dir}/{match_id}_timeline.json"
        if not os.path.exists(file_path):
            print(f"Error: The file {file_path} does not exist!")
            return None
        with open(file_path, "r") as f:
            return json.load(f)

    def extract_15min_features(self, match_id: str) -> dict[str, str | int] | None:
        timeline_data = self.load_timeline_json(match_id)
        if not timeline_data:
            return None

        match_features: dict[str, str | int] = {"match_id": match_id}

        try:
            if len(timeline_data["info"]["frames"]) <= 15:
                print(f"Match {match_id} ended before 15 minutes. Skipping.")
                return None

            players = timeline_data["info"]["frames"][15]["participantFrames"]

            mapping = {
                "gold": ["totalGold"],
                "xp": ["xp"],
                "cs": ["minionsKilled", "jungleMinionsKilled"],
            }

            for pid, stats in players.items():
                for suffix, riot_keys in mapping.items():
                    total_value = sum(stats[key] for key in riot_keys)
                    match_features[f"p{pid}_{suffix}"] = total_value

        except (KeyError, IndexError) as e:
            print(f"Could not parse timeline for match {match_id}: {e}")
            return None

        return match_features

    def extract_match_outcome(self, match_id: str) -> int | None:
        data = self.load_match_json(match_id)
        if not data:
            return None

        participants = data["info"]["participants"]
        player_1_win = participants[0]["win"]

        # 1 for Win (event occurred), 0 for Loss (event did not occur)
        return 1 if player_1_win else 0


if __name__ == "__main__":
    processor = RiotDataProcessor()
    test_id = "EUW1_7865877982"

    print("--- Running Component Tests ---")

    features = processor.extract_15min_features(test_id)
    outcome = processor.extract_match_outcome(test_id)

    if features is not None and outcome is not None:
        features["target_team1_win"] = outcome
        print("\nSuccess!\n")
        print(features)
