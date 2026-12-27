
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def generate_dataset():
    data = {
        "area": [45, 50, 55, 60, 65, 70, 75, 80, 85, 90,
                 95, 100, 105, 110, 115, 120, 125, 130, 135, 140],
        "rooms": [2, 2, 2, 3, 3, 3, 3, 3, 4, 4,
                  4, 4, 4, 4, 5, 5, 5, 5, 5, 6],
        "age": [20, 15, 10, 18, 12, 8, 15, 10, 5, 12,
                8, 5, 10, 7, 5, 3, 8, 4, 2, 1],
        "price": [120, 135, 150, 165, 180, 195, 205, 220, 240, 250,
                  270, 285, 300, 315, 335, 350, 365, 380, 400, 420]
    }

    return pd.DataFrame(data)


def train_model():
    df = generate_dataset()

    X = df[["area", "rooms", "age"]]
    y = df["price"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    os.makedirs("artifacts", exist_ok=True)

    model_path = "artifacts/house_price_model.joblib"
    joblib.dump(model, model_path)

    metrics = {
        "MAE": mae,
        "MSE": mse,
        "R2": r2
    }

    metrics_path = "artifacts/metrics.csv"
    pd.DataFrame([metrics]).to_csv(metrics_path, index=False)

    print("Model training completed successfully.")
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    print(f"MAE: {mae:.4f}")
    print(f"MSE: {mse:.4f}")
    print(f"R2: {r2:.4f}")
    print(f"Model saved to: {model_path}")
    print(f"Metrics saved to: {metrics_path}")


if __name__ == "__main__":
    train_model()
