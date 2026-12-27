from kfp import Client

client = Client(host="http://localhost:8888")

pipeline_name = "House Price Prediction"

pipeline = client.upload_pipeline(
    pipeline_package_path="house_price_pipeline.yaml",
    pipeline_name=pipeline_name
)

print(f"Pipeline uploaded successfully. ID: {pipeline.pipeline_id}")

experiment = client.create_experiment(
    name="House Price Prediction Experiment"
)

run = client.run_pipeline(
    experiment_id=experiment.experiment_id,
    job_name="House Price Prediction Run",
    pipeline_id=pipeline.pipeline_id,
    params={
        "area": 100.0,
        "rooms": 4,
        "age": 5
    }
)

print(f"Pipeline run started. ID: {run.run_id}")
print(f"Run URL: http://localhost:8080/#/runs/details/{run.run_id}")