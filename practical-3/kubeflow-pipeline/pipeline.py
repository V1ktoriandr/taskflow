
from kfp import dsl, compiler


@dsl.component(
    base_image="python:3.12",
    packages_to_install=["pandas==3.1.2", "scikit-learn==1.10.0", "joblib==1.6.0"]
)
def train_component(model_path: dsl.Output[dsl.Model]):
    import os
    import joblib
    import pandas as pd

    from sklearn.linear_model import LinearRegression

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

    df = pd.DataFrame(data)

    X = df[["area", "rooms", "age"]]
    y = df["price"]

    model = LinearRegression()
    model.fit(X, y)

    os.makedirs(model_path.path, exist_ok=True)
    joblib.dump(model, os.path.join(model_path.path, "model.joblib"))

    model_path.metadata["framework"] = "scikit-learn"
    model_path.metadata["algorithm"] = "LinearRegression"

    print("Model training completed.")
    print(f"Training samples: {len(X)}")


@dsl.component(
    base_image="python:3.12",
    packages_to_install=["pandas==3.1.2", "scikit-learn==1.10.0", "joblib==1.6.0"]
)
def prediction_component(
    model_path: dsl.Input[dsl.Model],
    area: float,
    rooms: int,
    age: int
) -> float:
    import os
    import joblib
    import pandas as pd

    model_file = os.path.join(model_path.path, "model.joblib")
    model = joblib.load(model_file)

    input_data = pd.DataFrame([{
        "area": area,
        "rooms": rooms,
        "age": age
    }])

    prediction = model.predict(input_data)[0]

    print("Prediction completed.")
    print(f"Area: {area}")
    print(f"Rooms: {rooms}")
    print(f"Age: {age}")
    print(f"Predicted price: {prediction:.2f}")

    return float(prediction)


@dsl.pipeline(
    name="house-price-prediction-pipeline",
    description="ML pipeline for training a house price model and predicting property prices."
)
def house_price_pipeline(
    area: float = 100.0,
    rooms: int = 4,
    age: int = 5
):
    training_task = train_component()

    prediction_task = prediction_component(
        model_path=training_task.outputs["model_path"],
        area=area,
        rooms=rooms,
        age=age
    )

    prediction_task.set_display_name("House Price Prediction")


if __name__ == "__main__":
    compiler.Compiler().compile(
        pipeline_func=house_price_pipeline,
        package_path="house_price_pipeline.yaml"
    )

    print("Pipeline compiled successfully.")
    print("Output file: house_price_pipeline.yaml")
