import os

import requests
from dotenv import load_dotenv

load_dotenv()


class RiotDataCollector:
    def __init__(self):
        self.api_key = os.getenv("RIOT_API_KEY")
        self.headers = {"X-Riot-Token": self.api_key}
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
        """
        Étape 2 : Récupérer une liste de Match IDs à partir du PUUID d'un joueur.
        Endpoint ciblé : /lol/match/v5/matches/by-puuid/{puuid}/ids
        """

        response = self._make_request(
            url=f"{self.routing_url}/lol/match/v5/matches/by-puuid/{puuid}/ids?count={count}&type=ranked"
        )
        if isinstance(response, list):
            return response

        raise TypeError(
            "Riot API did not return the expected list format for match IDs."
        )

    def fetch_and_save_match_data(self, match_id: str):
        """
        Étape 3 : Télécharger les données globales du match ET la timeline,
        puis les sauvegarder dans des fichiers JSON locaux.
        Endpoints ciblés :
          - Match global : /lol/match/v5/matches/{matchId}
          - Timeline : /lol/match/v5/matches/{matchId}/timeline
        """
        pass


if __name__ == "__main__":
    # Instantiate the data collector
    collector = RiotDataCollector()

    # Target a high-elo pro player for testing (e.g., Faker on KR, or a LFL pro on EUW)
    # Replace with an active Riot ID that matches your routing region
    test_game_name = "Cabochad"
    test_tag_line = "546"

    print(
        f"--- Starting Riot API Connection Test for {test_game_name}#{test_tag_line} ---"
    )

    try:
        # Step 1: Fetch PUUID
        print("Fetching PUUID...")
        player_puuid = collector.get_puuid_by_riot_id(test_game_name, test_tag_line)
        print(f"Successfully retrieved PUUID: {player_puuid}\n")

        # Step 2: Fetch Match IDs
        print("Fetching recent ranked match IDs...")
        match_ids = collector.get_match_ids_by_puuid(player_puuid, count=5)
        print(f"Successfully retrieved {len(match_ids)} matches:")
        print(match_ids)
        print("\n--- Test Completed Successfully! ---")

    except PermissionError as e:
        print(f"[AUTH ERROR] Access denied: {e}")
        print(
            "Please check that your RIOT_API_KEY in the .env file is correct and not expired."
        )

    except FileNotFoundError as e:
        print(f"[DATA ERROR] Player or resource not found: {e}")
        print(
            f"Could not find the account {test_game_name}#{test_tag_line}. Verify the spelling and region."
        )

    except ConnectionError as e:
        print(f"[NETWORK ERROR] Connection failed: {e}")
        print("Please check your internet connection or Riot API status.")

    except Exception as e:
        print(f"[UNEXPECTED ERROR] An unhandled exception occurred: {e}")
