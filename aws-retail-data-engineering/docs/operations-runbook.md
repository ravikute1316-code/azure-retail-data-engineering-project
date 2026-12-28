# Operations runbook

## Daily checks
1. Check Glue job run status and duration in AWS Glue.
2. Review CloudWatch logs for exceptions, input paths, output paths, and row counts.
3. Compare raw, curated, and quarantined record counts.
4. Confirm Glue crawler completed and Athena tables are current.
5. Run Athena quality queries and investigate unexpected duplicates or null keys.

## Common failures
| Symptom | Checks | Corrective action |
|---|---|---|
| Glue job cannot read S3 | Bucket, prefix, region, IAM role | Correct path and grant least-privilege s3:GetObject/ListBucket |
| Access denied writing output | Target prefix and role policy | Grant s3:PutObject to only the required output prefix |
| No input records | S3 object names and folder layout | Upload CSVs to raw/customers, raw/products, raw/sales |
| Schema/type errors | CSV headers and malformed values | Validate source schema and cast columns explicitly |
| Athena table not found | Glue database, crawler, table location | Run crawler and verify table registration |
| Athena query fails | Column names, data types, result location | Align SQL with catalog schema and configure result bucket |
| Unexpected quarantine volume | reject_reason and source rows | Inspect invalid records and correct source data or validation rules |

## Operational improvements to consider
- Add job bookmarks or an incremental watermark to avoid full reprocessing.
- Use idempotent output paths and a run-specific staging prefix before publishing.
- Store source file name, ingestion timestamp, and batch ID for traceability.
- Configure retries, timeout, concurrency limits, and failure notifications.
- Add CloudWatch metrics/alarms for job failures and abnormal row-count changes.
- Apply encryption, IAM least privilege, S3 lifecycle policies, and audit logging.

## Recovery
Re-run the Glue job after correcting the source or permissions. The curated outputs are overwritten by this sample batch job, while quarantine output is appended. For production, make quarantine run-specific and implement a controlled publish/swap process to prevent mixed batches.
