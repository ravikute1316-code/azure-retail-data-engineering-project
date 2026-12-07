# Solution architecture

```mermaid
flowchart TD
 A[Customer CSV] --> B[Azure Data Factory]
 C[Product CSV] --> B
 D[Sales CSV] --> B
 B --> E[ADLS Gen2 Bronze]
 E --> F[Azure Databricks / PySpark]
 F --> G[ADLS Gen2 Silver]
 G --> H[Gold Aggregations]
 H --> I[Azure SQL DB / Synapse]
 I --> J[Power BI Reporting]
```

ADF orchestrates ingestion. ADLS Gen2 stores the medallion layers. Databricks performs cleansing, validation, deduplication, and aggregation. The serving layer supports SQL analytics and dashboards.

## Example lake folders
- bronze/customers/
- bronze/products/
- bronze/sales/
- silver/customers/
- silver/products/
- silver/sales/
- gold/daily_sales/
- gold/category_sales/
- gold/customer_summary/
