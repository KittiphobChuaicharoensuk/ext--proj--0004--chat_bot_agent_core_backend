CREATE TABLE IF NOT EXISTS products (
    sku         TEXT    PRIMARY KEY,
    name_th     TEXT    NOT NULL,
    category    TEXT    NOT NULL,
    shade       TEXT,                       -- NULL for products with no shade
    price_thb   REAL    NOT NULL,
    stock_qty   INTEGER NOT NULL DEFAULT 0,
    is_in_stock INTEGER NOT NULL DEFAULT 0  -- 1 / 0 (SQLite has no bool type)
);