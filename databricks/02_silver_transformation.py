from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import IntegerType, DoubleType

BRONZE = "abfss://retail@<storage-account>.dfs.core.windows.net/bronze"
SILVER = "abfss://retail@<storage-account>.dfs.core.windows.net/silver"

def read_delta(entity):
    return spark.read.format("delta").load(f"{BRONZE}/{entity}/")

customers = (read_delta("customers")
    .withColumn("customer_id", F.col("customer_id").cast(IntegerType()))
    .withColumn("email", F.lower(F.trim("email")))
    .withColumn("city", F.initcap(F.trim("city")))
    .filter(F.col("customer_id").isNotNull())
    .dropDuplicates(["customer_id"]))
customers.write.format("delta").mode("overwrite").save(f"{SILVER}/customers")

products = (read_delta("products")
    .withColumn("product_id", F.col("product_id").cast(IntegerType()))
    .withColumn("unit_price", F.col("unit_price").cast(DoubleType()))
    .withColumn("category", F.initcap(F.trim("category")))
    .filter(F.col("product_id").isNotNull() & (F.col("unit_price") >= 0))
    .dropDuplicates(["product_id"]))
products.write.format("delta").mode("overwrite").save(f"{SILVER}/products")

sales = read_delta("sales")
w = Window.partitionBy("order_id").orderBy(F.col("order_date").desc())
sales = (sales
    .withColumn("order_id", F.col("order_id").cast(IntegerType()))
    .withColumn("customer_id", F.col("customer_id").cast(IntegerType()))
    .withColumn("product_id", F.col("product_id").cast(IntegerType()))
    .withColumn("quantity", F.col("quantity").cast(IntegerType()))
    .withColumn("unit_price", F.col("unit_price").cast(DoubleType()))
    .withColumn("total_amount", F.col("total_amount").cast(DoubleType()))
    .withColumn("order_date", F.to_date("order_date"))
    .withColumn("rn", F.row_number().over(w))
    .filter(F.col("rn") == 1).drop("rn")
    .filter(F.col("order_id").isNotNull() & F.col("customer_id").isNotNull() &
            F.col("product_id").isNotNull() & (F.col("quantity") > 0) &
            F.col("order_date").isNotNull()))
sales.write.format("delta").mode("overwrite").save(f"{SILVER}/sales")
