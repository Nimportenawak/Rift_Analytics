import json
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()


class RiotDataCollector:
    def __init__(self):
        api_key = os.getenv("RIOT_API_KEY")
        if not api_key:
            raise ValueError("Environment variable 'RIOT_API_KEY' is wrong or missing")

        self.api_key: str = api_key
        self.headers: dict[str, str] = {"X-Riot-Token": self.api_key}
        self.routing_url = "https://europe.api.riotgames.com"
        self.platform_url = "https://euw1.api.riotgames.com"

    def _make_request(self, url: str) -> dict | list:
        try:
            response = requests.get(url=url, headers=self.headers)

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"The Network is not available : {e}")

        if response.status_code == 200:
            return response.json()

        match response.status_code:
            case 403:
                raise PermissionError("Invalid or expired API Key.")
            case 429:
                raise RuntimeError("You reached the rate limit (Too many requests).")
            case 404:
                raise FileNotFoundError("The ressource doesn't exist")
            case _:
                raise RuntimeError(f"Unexpected status code : {response.status_code}")

    def get_puuid_by_riot_id(self, game_name: str, tag_line: str) -> str:
        response = self._make_request(
            url=f"{self.routing_url}/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        )
        if isinstance(response, dict):
            return str(response["puuid"])

        raise TypeError(
            "Riot API did not return the expected dictionary format for account data."
        )

    def get_match_ids_by_puuid(self, puuid: str, count: int = 20) -> list:
        response = self._make_request(
            url=f"{self.routing_url}/lol/match/v5/matches/by-puuid/{puuid}/ids?count={count}&type=ranked"
        )
        if isinstance(response, list):
            return response

        raise TypeError(
            "Riot API did not return the expected list format for match IDs."
        )

    def fetch_and_save_match_data(self, match_id: str, base_dir: str = "data_raw"):
        os.makedirs(f"{base_dir}/matches", exist_ok=True)
        os.makedirs(f"{base_dir}/timelines", exist_ok=True)

        match_response = self._make_request(
            url=f"{self.routing_url}/lol/match/v5/matches/{match_id}"
        )
        timeline_response = self._make_request(
            url=f"{self.routing_url}/lol/match/v5/matches/{match_id}/timeline"
        )

        match_file_path = f"{base_dir}/matches/{match_id}.json"
        with open(match_file_path, "w") as f:
            json.dump(match_response, f, indent=4)

        timeline_file_path = f"{base_dir}/timelines/{match_id}_timeline.json"
        with open(timeline_file_path, "w") as f:
            json.dump(timeline_response, f, indent=4)


if __name__ == "__main__":
    collector = RiotDataCollector()

    # --- High-ELO / Pro Player Test Configuration ---
    # To stress-test our model and pipeline against elite macro play,
    # we target "Caliste" (KC NEXT ADKING#EUW), a professional LoL player.
    # This allows us to benchmark the model's accuracy on Challenger-level data distributions.
    test_game_name = "KC NEXT ADKING"
    test_tag_line = "EUW"
    target_dir = "data_raw_caliste"

    print(
        f"--- Starting Full Data Collection Test for {test_game_name}#{test_tag_line} ---"
    )

    try:
        print("Fetching PUUID...")
        player_puuid = collector.get_puuid_by_riot_id(test_game_name, test_tag_line)
        print(f"Successfully retrieved PUUID: {player_puuid}\n")

        print("Fetching recent ranked match IDs...")
        match_ids = collector.get_match_ids_by_puuid(player_puuid, count=100)
        print(f"Found {len(match_ids)} matches to download: {match_ids}\n")

        print("Starting matches download...")
        downloaded_count = 0

        for match_id in match_ids:
            match_file_path = f"{target_dir}/matches/{match_id}.json"

            if os.path.exists(match_file_path):
                print(f"Match {match_id} already exists locally. Skipping download.")
                continue

            print(f"-> Downloading data for match: {match_id}...")
            collector.fetch_and_save_match_data(match_id, base_dir=target_dir)
            downloaded_count += 1

            time.sleep(1.2)

    except PermissionError as e:
        print(f"[AUTH ERROR] Access denied: {e}")
    except FileNotFoundError as e:
        print(f"[DATA ERROR] Resource not found: {e}")
    except ConnectionError as e:
        print(f"[NETWORK ERROR] Connection failed: {e}")
    except Exception as e:
        print(f"[UNEXPECTED ERROR] {e}")
