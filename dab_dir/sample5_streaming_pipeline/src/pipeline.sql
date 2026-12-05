-- Bronze: ingest new CSV files incrementally (Auto Loader via read_files)
CREATE OR REFRESH STREAMING TABLE bronze_orders AS
SELECT *, current_timestamp() AS ingested_at
FROM STREAM read_files(
  '${source_path}',
  format => 'csv',
  header => true
);

-- Silver: typed and validated. Rows failing expectations are dropped,
-- and the counts show up in the pipeline UI.
CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT valid_id EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT positive_amount EXPECT (amount > 0) ON VIOLATION DROP ROW
) AS
SELECT
  CAST(order_id AS INT) AS order_id,
  product,
  CAST(amount AS DOUBLE) AS amount,
  ingested_at
FROM STREAM bronze_orders;

-- Gold: aggregate
CREATE MATERIALIZED VIEW gold_sales_by_product AS
SELECT product, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS total_sales
FROM silver_orders
GROUP BY product;
