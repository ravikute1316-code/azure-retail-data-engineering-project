from pyspark.sql import functions as F

SILVER = "abfss://retail@<storage-account>.dfs.core.windows.net/silver"
GOLD = "abfss://retail@<storage-account>.dfs.core.windows.net/gold"

sales = spark.read.format("delta").load(f"{SILVER}/sales")
products = spark.read.format("delta").load(f"{SILVER}/products")
customers = spark.read.format("delta").load(f"{SILVER}/customers")
valid_sales = sales.filter(F.upper("order_status") != "CANCELLED")

daily = (valid_sales.groupBy("order_date")
    .agg(F.countDistinct("order_id").alias("order_count"),
         F.sum("quantity").alias("units_sold"),
         F.round(F.sum("total_amount"), 2).alias("gross_sales")))
daily.write.format("delta").mode("overwrite").save(f"{GOLD}/daily_sales")

category = (valid_sales.join(products, "product_id")
    .groupBy("category")
    .agg(F.countDistinct("order_id").alias("order_count"),
         F.sum("quantity").alias("units_sold"),
         F.round(F.sum("total_amount"), 2).alias("gross_sales")))
category.write.format("delta").mode("overwrite").save(f"{GOLD}/category_sales")

customer_summary = (valid_sales.join(customers, "customer_id")
    .groupBy("customer_id", "first_name", "last_name", "city", "state")
    .agg(F.countDistinct("order_id").alias("order_count"),
         F.round(F.sum("total_amount"), 2).alias("lifetime_spend")))
customer_summary.write.format("delta").mode("overwrite").save(f"{GOLD}/customer_summary")
