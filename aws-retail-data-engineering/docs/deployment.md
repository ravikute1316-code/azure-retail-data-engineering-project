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

## 7. Optional extensions
- Schedule the Glue job using EventBridge.
- Add Step Functions for multi-stage orchestration and retries.
- Add Redshift tables and load curated data using COPY from S3.
- Build QuickSight dashboards on Athena or Redshift.
- Add SNS notifications for job failures.

## Cleanup
Delete Glue jobs, crawlers, database tables, and S3 objects/buckets when finished. Check AWS Billing and Cost Explorer. Some services may incur charges even during experimentation.
