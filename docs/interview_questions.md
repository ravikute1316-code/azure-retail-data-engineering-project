# Interview preparation

## Project explanation
This is a self-initiated retail analytics data pipeline. ADF orchestrates ingestion of customer, product, and order CSV data into ADLS Gen2. Databricks with PySpark cleans, standardizes, validates, and deduplicates data. The solution follows Bronze, Silver, and Gold layers. Gold aggregates support daily sales, category performance, and customer lifetime spend reporting through SQL.

## Common interview questions
1. **Why ADF?** Managed orchestration and data movement with scheduling, monitoring, retries, and parameterized pipelines.
2. **Why ADLS Gen2?** Scalable data lake storage with hierarchical namespace and access controls.
3. **What is Medallion Architecture?** Bronze stores landed raw data, Silver stores cleaned/conformed data, and Gold stores curated business datasets.
4. **How do you remove duplicates?** Identify the business key and use dropDuplicates or a window with row_number when a deterministic latest-record rule exists.
5. **What is incremental loading?** Process only new/changed data using a watermark or change tracking, and advance it only after successful completion.
6. **How do you troubleshoot ADF failure?** Check Monitor, failed activity output, linked service, source availability, permissions, schema, and downstream logs; fix the root cause, rerun safely, and validate counts.
7. **How do you ensure data quality?** Check keys, nulls, duplicates, referential integrity, valid quantities, and amount calculations; quarantine invalid records.
8. **Why PySpark?** Distributed processing for large datasets and expressive DataFrame transformations.

## Be accurate
This repository is a portfolio implementation. Describe only the Azure services and steps you personally deployed and tested. Do not present it as a real client project or claim production metrics without evidence.
