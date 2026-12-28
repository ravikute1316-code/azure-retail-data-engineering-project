# AWS Retail Customer & Sales Data Engineering Pipeline

An AWS implementation of the retail data engineering use case in the parent repository. It demonstrates an S3 data lake, AWS Glue (PySpark) ETL, Glue Data Catalog, Athena SQL, and an optional Redshift serving layer.

> **Portfolio / learning project:** Uses synthetic retail data and deployment templates. Deploy and run it in your own AWS account before describing it as hands-on or production experience. No real customer data or credentials are included.

## Business scenario
Retail teams need trusted customer, product, and order data for analytics. Source CSVs may contain duplicate keys, missing fields, invalid quantities, inconsistent types, and incorrect sales amounts. This pipeline lands source files, validates and standardizes them, quarantines bad rows, and creates analytics-ready sales aggregates.

## Architecture
```text
Synthetic CSV files (customers, products, sales)
                 |
                 v
       Amazon S3 - raw/ (Bronze)
                 |
          AWS Glue ETL
       PySpark transformations
          /           \
         v             v
 S3 curated/       S3 quarantine/
 (Silver)          (invalid rows)
         |
         v
 AWS Glue Data Catalog
         |
         v
 Amazon Athena (SQL validation and analytics)
         |
         v
 Optional Amazon Redshift (warehouse)
         |
         v
 Amazon QuickSight (dashboards)

Orchestration: Apache Airflow (Amazon MWAA) schedules and monitors AWS Glue ETL
Monitoring: CloudWatch | Access: IAM
```

## S3 layout
- `s3://<bucket>/raw/customers/`
- `s3://<bucket>/raw/products/`
- `s3://<bucket>/raw/sales/`
- `s3://<bucket>/curated/customers/`
- `s3://<bucket>/curated/products/`
- `s3://<bucket>/curated/sales/`
- `s3://<bucket>/curated/gold/daily_sales/`
- `s3://<bucket>/quarantine/sales/`

## Repository contents
- `glue/retail_etl.py` — Glue 4.0-compatible PySpark ETL job.
- `dags/aws_retail_daily_etl.py` — Apache Airflow DAG that schedules and waits for the Glue job.
- `dags/requirements.txt` — Airflow Amazon provider dependency.
- `sql/athena_analytics.sql` — Athena reporting and validation queries.
- `sql/redshift_warehouse.sql` — optional Redshift serving-layer DDL.
- `config/job_parameters.example.json` — example job parameters; replace placeholders.
- `scripts/upload_sample_data.sh` — upload local CSV files to S3.
- `datasets/` — small synthetic CSV files for local experimentation.
- `docs/deployment.md` — setup and deployment walkthrough.
- `docs/operations-runbook.md` — monitoring and troubleshooting notes.

## Data quality rules
1. Customer, product, and order identifiers must be populated.
2. Customer and product IDs in sales must exist in their respective reference datasets.
3. Quantity and unit price must be positive.
4. Sales amount must equal quantity multiplied by unit price (within a small rounding tolerance).
5. Duplicate order IDs are removed deterministically; invalid rows are written to quarantine rather than silently discarded.

## Quick start
1. Create an S3 bucket and upload CSV files using `scripts/upload_sample_data.sh`.
2. Create an AWS Glue database, for example `retail_analytics`.
3. Create a Glue ETL job using Glue 4.0 / Spark 3 and upload `glue/retail_etl.py`.
4. Set the job parameters described in `config/job_parameters.example.json`.
5. Run the job and inspect curated and quarantine prefixes in S3.
6. Deploy the Airflow DAG to Amazon MWAA (or compatible Airflow), configure the AWS connection using the environment's IAM role, update the bucket and job settings, and enable the daily schedule.
7. Create Glue Catalog tables (crawler or explicit table definitions), then run `sql/athena_analytics.sql` in Athena.

See [deployment guide](docs/deployment.md), [Airflow DAG](dags/aws_retail_daily_etl.py), and [operations runbook](docs/operations-runbook.md).

## Security and cost
Use an IAM role for Glue with least-privilege S3 and Glue permissions. Do not hard-code access keys. Enable S3 encryption and block public access. Glue, Athena, Redshift, and QuickSight can incur charges; stop or remove resources after practice and check current AWS pricing.

## Resume integrity
This is a self-initiated portfolio project using synthetic data. Only claim services, implementation tasks, and outcomes you have personally deployed, tested, and can explain in an interview. Do not claim production deployment, client ownership, or unmeasured performance improvements.
