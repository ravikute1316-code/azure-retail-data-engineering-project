import sys
from datetime import datetime

from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# Required Glue job arguments:
# --JOB_NAME --SOURCE_BUCKET --TARGET_BUCKET
# Optional: --SOURCE_PREFIX (default raw), --TARGET_PREFIX (default curated),
#           --QUARANTINE_PREFIX (default quarantine)

args = getResolvedOptions(
    sys.argv,
    ["JOB_NAME", "SOURCE_BUCKET", "TARGET_BUCKET"]
)
source_prefix = "raw"
target_prefix = "curated"
quarantine_prefix = "quarantine"

for i, arg in enumerate(sys.argv):
    if arg == "--SOURCE_PREFIX":
        source_prefix = sys.argv[i + 1].strip("/")
    elif arg == "--TARGET_PREFIX":
        target_prefix = sys.argv[i + 1].strip("/")
    elif arg == "--QUARANTINE_PREFIX":
        quarantine_prefix = sys.argv[i + 1].strip("/")

sc = SparkContext.getOrCreate()
glue_context = GlueContext(sc)
spark = glue_context.spark_session
job = Job(glue_context)
job.init(args["JOB_NAME"], args)

source = f"s3://{args['SOURCE_BUCKET']}/{source_prefix}"
target = f"s3://{args['TARGET_BUCKET']}/{target_prefix}"
quarantine = f"s3://{args['TARGET_BUCKET']}/{quarantine_prefix}"
run_ts = datetime.utcnow().isoformat(timespec="seconds")

def read_csv(entity):
    return (
        spark.read.option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{source}/{entity}/")
    )

# Read source entities.
customers = read_csv("customers")
products = read_csv("products")
sales = read_csv("sales")

# Standardize identifiers and remove duplicate dimension records.
customers = (
    customers.withColumn("customer_id", F.trim(F.col("customer_id").cast("string")))
    .withColumn("customer_name", F.trim(F.col("customer_name")))
    .dropDuplicates(["customer_id"])
)
products = (
    products.withColumn("product_id", F.trim(F.col("product_id").cast("string")))
    .withColumn("category", F.trim(F.col("category")))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .dropDuplicates(["product_id"])
)

sales = (
    sales.withColumn("order_id", F.trim(F.col("order_id").cast("string")))
    .withColumn("customer_id", F.trim(F.col("customer_id").cast("string")))
    .withColumn("product_id", F.trim(F.col("product_id").cast("string")))
    .withColumn("quantity", F.col("quantity").cast("int"))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .withColumn("order_date", F.to_date("order_date"))
    .withColumn("total_amount", F.col("total_amount").cast("double"))
    .withColumn("ingestion_timestamp", F.lit(run_ts))
)

# Reference checks and business validation.
valid_customer_ids = customers.select("customer_id").distinct()
valid_product_ids = products.select("product_id").distinct()
checked = (
    sales.join(valid_customer_ids.withColumn("customer_exists", F.lit(True)), "customer_id", "left")
    .join(valid_product_ids.withColumn("product_exists", F.lit(True)), "product_id", "left")
    .withColumn(
        "reject_reason",
        F.when(F.col("order_id").isNull() | (F.col("order_id") == ""), "MISSING_ORDER_ID")
        .when(F.col("customer_exists").isNull(), "UNKNOWN_CUSTOMER")
        .when(F.col("product_exists").isNull(), "UNKNOWN_PRODUCT")
        .when(F.col("order_date").isNull(), "INVALID_ORDER_DATE")
        .when(F.col("quantity").isNull() | (F.col("quantity") <= 0), "INVALID_QUANTITY")
        .when(F.col("unit_price").isNull() | (F.col("unit_price") <= 0), "INVALID_UNIT_PRICE")
        .when(F.col("total_amount").isNull(), "MISSING_TOTAL_AMOUNT")
        .when(F.abs(F.col("total_amount") - (F.col("quantity") * F.col("unit_price"))) > 0.01, "AMOUNT_MISMATCH")
    )
)

# Keep one row per order_id. For production, define a source event timestamp
# and use it in the window ordering to select the latest record deterministically.
dedupe_window = Window.partitionBy("order_id").orderBy(F.col("ingestion_timestamp").desc())
checked = checked.withColumn("duplicate_rank", F.row_number().over(dedupe_window))
valid = checked.filter(F.col("reject_reason").isNull() & (F.col("duplicate_rank") == 1))
invalid = checked.filter(F.col("reject_reason").isNotNull())

# Remove helper columns and write partitioned Parquet outputs.
valid_sales = valid.drop("customer_exists", "product_exists", "reject_reason", "duplicate_rank")
invalid_sales = invalid.drop("customer_exists", "product_exists", "duplicate_rank")

customers.write.mode("overwrite").parquet(f"{target}/customers/")
products.write.mode("overwrite").parquet(f"{target}/products/")
valid_sales.write.mode("overwrite").partitionBy("order_date").parquet(f"{target}/sales/")
invalid_sales.write.mode("append").parquet(f"{quarantine}/sales/")

# Gold layer: daily and category sales metrics.
gold_daily = (
    valid_sales.groupBy("order_date")
    .agg(
        F.countDistinct("order_id").alias("order_count"),
        F.sum("quantity").alias("units_sold"),
        F.round(F.sum("total_amount"), 2).alias("revenue")
    )
)
gold_daily.write.mode("overwrite").parquet(f"{target}/gold/daily_sales/")

gold_category = (
    valid_sales.join(products.select("product_id", "category"), "product_id", "left")
    .groupBy("category")
    .agg(
        F.countDistinct("order_id").alias("order_count"),
        F.sum("quantity").alias("units_sold"),
        F.round(F.sum("total_amount"), 2).alias("revenue")
    )
)
gold_category.write.mode("overwrite").parquet(f"{target}/gold/category_sales/")

print(f"Valid sales rows: {valid_sales.count()}")
print(f"Quarantined sales rows: {invalid_sales.count()}")
job.commit()
