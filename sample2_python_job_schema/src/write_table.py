import sys

from pyspark.sql import SparkSession

catalog, schema = sys.argv[1], sys.argv[2]
spark = SparkSession.builder.getOrCreate()

df = spark.createDataFrame(
    [(1, "alpha"), (2, "beta"), (3, "gamma")],
    ["id", "name"],
)

target = f"{catalog}.{schema}.demo_table"
df.write.mode("overwrite").saveAsTable(target)
print(f"Wrote {df.count()} rows to {target}")
