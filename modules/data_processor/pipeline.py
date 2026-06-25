import os

import pandas as pd
from processor import RiotDataProcessor


class DataPipeline:
    def __init__(self, base_dir: str = "data_raw") -> None:
        self.processor = RiotDataProcessor(base_dir=base_dir)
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
    DATASET_NAME = "caliste"

    if DATASET_NAME == "caliste":
        source_dir = "data_raw_caliste"
        output_path = "data_processed/matches_caliste_15min.csv"
    else:
        source_dir = "data_raw"
        output_path = "data_processed/matches_15min.csv"

    pipeline = DataPipeline(base_dir=source_dir)

    print(f"--- Running Pipeline on {DATASET_NAME.upper()} Dataset ---")

    df = pipeline.process_all_matches()

    try:
        assert isinstance(df, pd.DataFrame), "Error: Did not return a DataFrame."
        assert not df.empty, "Error: The DataFrame is empty!"

        print("\nAll pipeline tests passed successfully!")
        print(
            f"Dataset Dimensions: {df.shape[0]} matches (rows) x {df.shape[1]} columns"
        )

        os.makedirs("data_processed", exist_ok=True)

        df.to_csv(output_path, index=False)
        print(f"Dataset successfully saved to: {output_path}")

    except AssertionError as e:
        print(f"\n{e}")
