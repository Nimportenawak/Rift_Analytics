from typing import cast

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def load_and_preprocess_data(file_path: str) -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(file_path)

    y = cast(pd.Series, df["target_team1_win"])
    X = df.drop(columns=["target_team1_win", "match_id"])

    return X, y


def split_and_train(
    X: pd.DataFrame, y: pd.Series
) -> tuple[LogisticRegression, pd.DataFrame, pd.Series]:
    t_feat, ts_feat, training_target, test_target = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    training_features = cast(pd.DataFrame, t_feat)
    test_features = cast(pd.DataFrame, ts_feat)

    scaler = StandardScaler()

    scaled_train = pd.DataFrame(
        scaler.fit_transform(training_features), columns=training_features.columns
    )
    scaled_test = pd.DataFrame(
        scaler.transform(test_features), columns=test_features.columns
    )

    model = LogisticRegression(max_iter=1000)
    model.fit(scaled_train, training_target)

    return (model, cast(pd.DataFrame, scaled_test), cast(pd.Series, test_target))


def evaluate_model(
    model: LogisticRegression, X_test: pd.DataFrame, y_test: pd.Series
) -> None:
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print("-" * 40)
    print(f"Model accuracy : {accuracy * 100:.2f}%")
    print("-" * 40)


if __name__ == "__main__":
    CURRENT_DATASET = "data_processed/matches_caliste_15min.csv"

    print(f"Dataset loading : {CURRENT_DATASET}...")
    X, y = load_and_preprocess_data(CURRENT_DATASET)
    print(f"Dataset loaded successfully : {X.shape[0]} matches found.")

    print("\nTrain/Test split, scaling and model training...")
    model, X_test, y_test = split_and_train(X, y)
    print("Model trained successfuly!")

    print("\nModel evaluation on test data...")
    evaluate_model(model, X_test, y_test)
