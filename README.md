# Azure Retail Customer & Sales Data Engineering Pipeline

A self-initiated portfolio project demonstrating an end-to-end retail data pipeline using Azure Data Factory (ADF), Azure Data Lake Storage Gen2 (ADLS), Azure Databricks with PySpark, and Azure SQL / Synapse Analytics.

> **Project status:** Reference implementation and deployment guide. Deploy and test the Azure resources in your own subscription before describing this as hands-on Azure experience.

## Business scenario
Retail teams need reliable customer, product, and order data for reporting. Incoming CSV files can contain duplicates, missing values, inconsistent data types, and invalid sales records. This project demonstrates how to ingest, clean, validate, and aggregate that data.

## Architecture
```text
Customer / Product / Sales CSV files
                |
                v
       Azure Data Factory
                |
                v
       ADLS Gen2 - Bronze
                |
                v
    Azure Databricks (PySpark)
                |
                v
        ADLS Gen2 - Silver
                |
                v
       Gold business aggregates
                |
                v
   Azure SQL DB / Synapse Analytics
                |
                v
        Power BI reporting
```

## Medallion layers
- **Bronze:** Raw source data landed with ingestion metadata.
- **Silver:** Cleaned, standardized, deduplicated, and validated records.
- **Gold:** Business-ready aggregates such as daily sales, category sales, and customer lifetime spend.

## Repository structure
- `datasets/` — synthetic customer, product, and sales CSV datasets.
- `databricks/` — PySpark ingestion, transformation, aggregation, and data-quality scripts.
- `adf/` — ADF pipeline design and parameter reference.
- `sql/` — SQL table definitions and validation/reporting queries.
- `architecture/` — solution architecture.
- `docs/` — operations runbook and interview preparation.
- `config/` — example configuration without credentials.

## Deployment outline
1. Create an Azure resource group and ADLS Gen2 storage account with hierarchical namespace enabled.
2. Create the required containers/folders for Bronze, Silver, and Gold.
3. Configure ADF linked services and datasets using managed identity where possible.
4. Build the ingestion pipeline based on `adf/pipeline_design.md`.
5. Configure Databricks access to ADLS securely and run the notebooks/scripts.
6. Create serving-layer tables using `sql/create_tables.sql`.
7. Validate row counts, referential integrity, duplicates, and amount calculations.
8. Monitor ADF pipeline runs and Databricks job logs.

## Data quality rules
- Customer, product, and order keys must be present and unique.
- Sales customer/product keys must match reference data.
- Quantity must be positive.
- Total amount should equal quantity multiplied by unit price, within rounding tolerance.
- Invalid records should be quarantined and counted rather than silently ignored.

## Important
This is a self-initiated portfolio project using synthetic data, not a real client implementation. Do not claim a real client, production deployment, or measured business improvements unless you have independently completed and verified that work. The ADF JSON/design files are references, not ready-to-deploy ARM templates. Never commit passwords, access keys, SAS tokens, or connection strings.


## AWS implementation

An AWS version of this retail data engineering use case is available in [`aws-retail-data-engineering/`](aws-retail-data-engineering/README.md). It uses Amazon S3, AWS Glue with PySpark, Glue Data Catalog, Athena, and an optional Redshift serving layer.
