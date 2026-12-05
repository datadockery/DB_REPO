CREATE OR REPLACE TABLE IDENTIFIER(:catalog || '.' || :schema || '.dab_sql_demo') AS
SELECT * FROM VALUES
  (1, 'red'),
  (2, 'green'),
  (3, 'blue') AS t(id, color);

SELECT color, COUNT(*) AS n
FROM IDENTIFIER(:catalog || '.' || :schema || '.dab_sql_demo')
GROUP BY color;
