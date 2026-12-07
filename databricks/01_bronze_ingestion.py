# ADF normally performs the source-to-Bronze copy.
# This notebook is a local/Databricks landing example.
from pyspark.sql import functions as F

BRONZE = "abfss://retail@<storage-account>.dfs.core.windows.net/bronze"
SOURCE = "/mnt/project/datasets"  # Replace with an accessible source path.

for entity in ["customers", "products", "sales"]:
    df = spark.read.option("header", True).option("inferSchema", True).csv(f"{SOURCE}/{entity}.csv")
    path = f"{BRONZE}/{entity}/"
    (df.withColumn("_ingested_at_utc", F.current_timestamp())
       .write.format("delta").mode("append").save(path))
    print(f"{entity}: {df.count()} rows landed at {path}")
