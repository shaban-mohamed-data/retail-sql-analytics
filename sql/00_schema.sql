DROP TABLE IF EXISTS raw_lines;
CREATE TABLE raw_lines (
  sheet       TEXT,
  invoice     TEXT,
  stock_code  TEXT,
  description TEXT,
  quantity    INTEGER,
  invoice_ts  TEXT,
  price       REAL,
  customer_id TEXT,
  country     TEXT
);
