import os

import pandas as pd
from processor import RiotDataProcessor


class DataPipeline:
    def __init__(self) -> None:
        self.processor = RiotDataProcessor()
        self.match_dir = self.processor.matches_dir

    def process_all_matches(self) -> pd.DataFrame:
        dataset: list[dict[str, str | int]] = []
        all_files = os.listdir(self.match_dir)

        for filename in all_files:
            if filename.endswith(".json"):
                match_id = os.path.splitext(filename)[0]
                features = self.processor.extract_15min_features(match_id)
                outcome = self.processor.extract_match_outcome(match_id)

                if features is not None and outcome is not None:
                    features["target_team1_win"] = outcome
                    dataset.append(features)

        return pd.DataFrame(dataset)


if __name__ == "__main__":
    pipeline = DataPipeline()

    print("--- Running Pipeline Tests ---")

    df = pipeline.process_all_matches()

    try:
        assert isinstance(df, pd.DataFrame), (
            "❌ Error: The pipeline did not return a pandas DataFrame!"
        )

        assert not df.empty, (
            "❌ Error: The DataFrame is empty! Did it find any valid .json files?"
        )

        assert "target_team1_win" in df.columns, (
            "❌ Error: The column 'target_team1_win' is missing from the DataFrame!"
        )

        print("\nAll pipeline tests passed successfully!")

        print("\n--- Pandas DataFrame Preview ---")
        print(df.head())

        print(
            f"\nDataset Dimensions: {df.shape[0]} matches (rows) x {df.shape[1]} columns"
        )

    except AssertionError as e:
        print(f"\n{e}")
