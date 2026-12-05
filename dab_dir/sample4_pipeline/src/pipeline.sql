CREATE MATERIALIZED VIEW raw_numbers AS
SELECT id, id * id AS squared
FROM range(1, 11);

CREATE MATERIALIZED VIEW even_numbers AS
SELECT * FROM raw_numbers WHERE id % 2 = 0;
