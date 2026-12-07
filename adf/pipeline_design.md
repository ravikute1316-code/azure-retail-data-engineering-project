# Azure Data Factory pipeline design

## Pipeline: pl_retail_ingestion
Parameters: p_entity, p_load_date, p_source_file, p_target_folder.

1. Get Metadata: verify that the source file exists.
2. If Condition: continue only when the file exists.
3. Copy Data: copy the CSV into ADLS Gen2 Bronze, partitioned by entity and load date.
4. Capture pipeline run ID, entity, start/end time, and status for audit.
5. Execute Databricks notebook with entity and storage paths as parameters.
6. Validate curated row counts and data-quality checks.
7. On failure, capture activity error details and notify support.

## Suggested linked services
- ls_adls_gen2: managed identity authentication.
- ls_azure_databricks: workspace connection using secure authentication.
- ls_azure_sql: managed identity where supported, otherwise secrets from Key Vault.

## Incremental loading
Use a watermark such as source modified_date or monotonically increasing order ID. Advance the watermark only after successful validation and load. Make writes idempotent so reruns do not duplicate data.

## Trigger
Use a daily schedule trigger for batch ingestion or a storage event trigger when files arrive.

**Note:** This is a build specification, not an exported ADF ARM template. Recreate linked services, datasets, activities, and triggers in your Azure subscription.
