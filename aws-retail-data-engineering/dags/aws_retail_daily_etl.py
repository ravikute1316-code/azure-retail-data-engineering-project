"""
Daily orchestration for the AWS retail Glue ETL pipeline.

Deploy this DAG to Amazon MWAA or an Airflow environment with the
apache-airflow-providers-amazon package installed. Create the Glue job
separately using glue/retail_etl.py before enabling this DAG.
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator

AWS_CONN_ID = "aws_default"  # Configure with IAM role credentials on MWAA.
GLUE_JOB_NAME = "aws-retail-pyspark-etl"
SOURCE_BUCKET = "YOUR-UNIQUE-RETAIL-BUCKET"
TARGET_BUCKET = "YOUR-UNIQUE-RETAIL-BUCKET"

default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="aws_retail_daily_etl",
    description="Schedule the retail PySpark ETL job on AWS Glue",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",  # Daily at 02:00 UTC; adjust to your business timezone.
    catchup=False,
    max_active_runs=1,
    tags=["retail", "aws", "glue", "pyspark"],
) as dag:
    run_retail_glue_etl = GlueJobOperator(
        task_id="run_retail_glue_etl",
        job_name=GLUE_JOB_NAME,
        aws_conn_id=AWS_CONN_ID,
        region_name="ap-south-1",
        script_args={
            "--SOURCE_BUCKET": SOURCE_BUCKET,
            "--TARGET_BUCKET": TARGET_BUCKET,
            "--SOURCE_PREFIX": "raw",
            "--TARGET_PREFIX": "curated",
            "--QUARANTINE_PREFIX": "quarantine",
        },
        wait_for_completion=True,
        verbose=True,
    )

    run_retail_glue_etl
