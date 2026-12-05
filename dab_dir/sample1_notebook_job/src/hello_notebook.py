# Databricks notebook source
# MAGIC %md
# MAGIC # Hello from a bundle
# MAGIC Deployed with Databricks Asset Bundles (DABs).

# COMMAND ----------

dbutils.widgets.text("greeting", "Hello")
greeting = dbutils.widgets.get("greeting")
print(greeting)

# COMMAND ----------

df = spark.range(5).withColumnRenamed("id", "n")
display(df)
