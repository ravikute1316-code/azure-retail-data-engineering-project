# Deployment guide

## Prerequisites
- AWS account and an IAM identity permitted to create S3 and Glue resources.
- AWS CLI v2 configured locally (`aws configure` or an approved SSO profile).
- Python familiarity and basic S3 / IAM knowledge.

## 1. Create an S3 bucket
Choose a globally unique bucket name and a region. Keep Block Public Access enabled and enable default server-side encryption.

```bash
aws s3 mb s3://YOUR-UNIQUE-RETAIL-BUCKET --region ap-south-1
```

## 2. Upload sample data
From the repository's AWS project directory:

```bash
chmod +x scripts/upload_sample_data.sh
./scripts/upload_sample_data.sh YOUR-UNIQUE-RETAIL-BUCKET
```

The script uploads the synthetic CSV files to raw/customers, raw/products, and raw/sales.

## 3. Create the Glue database
In AWS Glue Console, open Data Catalog > Databases and create `retail_analytics`. Alternatively:

```bash
aws glue create-database --database-input '{"Name":"retail_analytics","Description":"Retail portfolio analytics"}' --region ap-south-1
```

## 4. Create a Glue ETL job
1. Upload `glue/retail_etl.py` to an S3 scripts location.
2. Create an IAM role for Glue. Grant only the required read access to the source bucket and read/write access to target prefixes, plus required Glue and CloudWatch permissions.
3. In Glue Studio, create a Spark script job using Glue 4.0 or a compatible runtime.
4. Set job parameters:
   - `--SOURCE_BUCKET` = source bucket name
   - `--TARGET_BUCKET` = target bucket name
   - `--SOURCE_PREFIX` = raw
   - `--TARGET_PREFIX` = curated
   - `--QUARANTINE_PREFIX` = quarantine
5. Run the job and review CloudWatch logs.

For a simple first run, SOURCE_BUCKET and TARGET_BUCKET can be the same bucket. For stronger isolation, use separate buckets and configure the role accordingly.

## 5. Catalog curated outputs
Create Glue crawlers for the curated customers, products, sales, and gold prefixes. Use database `retail_analytics`. Run the crawlers after the ETL job completes. Confirm table and column names before executing Athena queries.

## 6. Query with Athena
Set an Athena query result location in a private S3 prefix, such as `s3://YOUR-UNIQUE-RETAIL-BUCKET/athena-results/`. Run `sql/athena_analytics.sql` after checking the catalog table schemas.

## 7. Orchestrate the Glue job with Apache Airflow

Use Amazon Managed Workflows for Apache Airflow (MWAA), or another supported Airflow deployment.

1. Create an MWAA environment and an execution role. Grant the role least-privilege permissions to start, inspect, and read status for the named Glue job, plus the S3 access required by MWAA for its DAGs, plugins, and logs.
2. Create the Glue job using `glue/retail_etl.py` first. The DAG does not create the Glue job; it triggers the existing job.
3. Upload `dags/aws_retail_daily_etl.py` to the MWAA DAGs S3 bucket under the configured DAG folder.
4. Install a version of `apache-airflow-providers-amazon` compatible with your Airflow version, using `dags/requirements.txt` as a starting point. For MWAA, pin a provider version supported by the selected MWAA Airflow version.
5. Configure the Airflow AWS connection `aws_default` to use the MWAA execution role / role-based credentials. Avoid embedding access keys in the DAG.
6. Edit `GLUE_JOB_NAME`, `SOURCE_BUCKET`, `TARGET_BUCKET`, and `region_name` in the DAG to match your deployment.
7. Enable `aws_retail_daily_etl` in the Airflow UI. The sample cron schedule runs daily at 02:00 UTC. The task waits for Glue completion and retries twice after failures.
8. Monitor task runs in Airflow and Glue job logs in CloudWatch.

The sample DAG is a starter orchestration example. Validate provider compatibility and IAM permissions in your target environment before use.

## 8. Optional extensions
- Add Step Functions for more complex multi-stage workflows.
- Add Redshift tables and load curated data using COPY from S3.
- Build QuickSight dashboards on Athena or Redshift.
- Add SNS notifications for job failures.

## Cleanup
Delete Glue jobs, crawlers, database tables, and S3 objects/buckets when finished. Check AWS Billing and Cost Explorer. Some services may incur charges even during experimentation.
