from pyspark import pipelines as dp
from pyspark.sql import functions as F

# Set in databricks.yml under pipelines.<name>.configuration
source_path = spark.conf.get("source_path")


# Bronze: ingest new CSV files incrementally (Auto Loader)
@dp.table(name="bronze_orders")
def bronze_orders():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("header", "true")
        .load(source_path)
        .withColumn("ingested_at", F.current_timestamp())
    )


# Silver: typed and validated. Rows failing an expectation are dropped,
# and the counts show up in the pipeline UI.
@dp.table(name="silver_orders")
@dp.expect_or_drop("valid_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def silver_orders():
    return spark.readStream.table("bronze_orders").select(
        F.col("order_id").cast("int").alias("order_id"),
        "product",
        F.col("amount").cast("double").alias("amount"),
        "ingested_at",
    )


# Gold: aggregate
@dp.materialized_view(name="gold_sales_by_product")
def gold_sales_by_product():
    return (
        spark.read.table("silver_orders")
        .groupBy("product")
        .agg(
            F.count("*").alias("orders"),
            F.round(F.sum("amount"), 2).alias("total_sales"),
        )
    )
