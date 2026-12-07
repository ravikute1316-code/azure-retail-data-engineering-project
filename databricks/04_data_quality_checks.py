from pyspark.sql import functions as F

SILVER = "abfss://retail@<storage-account>.dfs.core.windows.net/silver"
customers = spark.read.format("delta").load(f"{SILVER}/customers")
products = spark.read.format("delta").load(f"{SILVER}/products")
sales = spark.read.format("delta").load(f"{SILVER}/sales")

checks = {
    "duplicate_customer_ids": customers.count() - customers.select("customer_id").distinct().count(),
    "duplicate_product_ids": products.count() - products.select("product_id").distinct().count(),
    "duplicate_order_ids": sales.count() - sales.select("order_id").distinct().count(),
    "invalid_quantity": sales.filter(F.col("quantity") <= 0).count(),
    "invalid_amount": sales.filter(F.abs(F.col("total_amount") -
                                         F.col("quantity") * F.col("unit_price")) > 0.02).count()
}
for name, failures in checks.items():
    print(f"{name}: {failures}")
if any(count > 0 for count in checks.values()):
    raise ValueError(f"Data quality checks failed: {checks}")
