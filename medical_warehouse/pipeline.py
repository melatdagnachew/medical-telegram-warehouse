from dagster import op, job, In, Nothing, ScheduleDefinition, Definitions
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@op
def scrape_telegram_data():
    subprocess.run(
        [sys.executable, "-m", "src.scraper"],
        cwd=ROOT,
        check=True,
    )


@op(ins={"start": In(Nothing)})
def load_raw_to_postgres():
    subprocess.run(
        [sys.executable, "-m", "src.load_raw_to_postgres"],
        cwd=ROOT,
        check=True,
    )


@op(ins={"start": In(Nothing)})
def run_dbt_transformations():
    subprocess.run(
        ["dbt", "run"],
        cwd=ROOT / "medical_warehouse",
        check=True,
    )


@op(ins={"start": In(Nothing)})
def run_yolo_enrichment():
    subprocess.run(
        [sys.executable, "-m", "src.yolo_detect"],
        cwd=ROOT,
        check=True,
    )


@op(ins={"start": In(Nothing)})
def load_image_detections():
    subprocess.run(
        [sys.executable, "-m", "src.load_image_detections"],
        cwd=ROOT,
        check=True,
    )


@job
def etl_pipeline():
    load = load_raw_to_postgres()
    dbt = run_dbt_transformations(load)
    yolo = run_yolo_enrichment(dbt)
    load_image_detections(yolo)
    

daily_schedule = ScheduleDefinition(
    job=etl_pipeline,
    cron_schedule="0 2 * * *",
)

defs = Definitions(
    jobs=[etl_pipeline],
    schedules=[daily_schedule],
)
