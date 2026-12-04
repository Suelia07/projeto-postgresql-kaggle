CREATE TABLE IF NOT EXISTS raw_sales (
    date TEXT,
    date_block_num TEXT,
    shop_id TEXT,
    item_id TEXT,
    item_price TEXT,
    item_cnt_day TEXT
);

CREATE TABLE IF NOT EXISTS raw_items (
    item_name TEXT,
    item_id TEXT,
    item_category_id TEXT
);

CREATE TABLE IF NOT EXISTS raw_categories (
    item_category_name TEXT,
    item_category_id TEXT
);

CREATE TABLE IF NOT EXISTS raw_shops (
    shop_name TEXT,
    shop_id TEXT
);

CREATE TABLE IF NOT EXISTS silver_shops (
    shop_id INTEGER PRIMARY KEY,
    shop_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver_categories (
    item_category_id INTEGER PRIMARY KEY,
    item_category_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver_items (
    item_id INTEGER PRIMARY KEY,
    item_name VARCHAR(255) NOT NULL,
    item_category_id INTEGER NOT NULL,
    CONSTRAINT fk_item_category
        FOREIGN KEY (item_category_id)
        REFERENCES silver_categories(item_category_id),
    CONSTRAINT chk_item_name
        CHECK (char_length(trim(item_name)) > 0)
);

CREATE TABLE IF NOT EXISTS silver_sales (
    id_venda BIGSERIAL PRIMARY KEY,
    data_venda DATE NOT NULL,
    date_block_num INTEGER NOT NULL
        CHECK (date_block_num BETWEEN 0 AND 11),
    shop_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    item_price NUMERIC(12,2) NOT NULL
        CHECK (item_price >= 0),
    item_cnt_day NUMERIC(10,3) NOT NULL,
    receita_linha NUMERIC(14,2)
        GENERATED ALWAYS AS (item_price * item_cnt_day) STORED,
    CONSTRAINT fk_sales_shop
        FOREIGN KEY (shop_id) REFERENCES silver_shops(shop_id),
    CONSTRAINT fk_sales_item
        FOREIGN KEY (item_id) REFERENCES silver_items(item_id),
    CONSTRAINT uq_sales
        UNIQUE (data_venda, shop_id, item_id)
);

CREATE TABLE IF NOT EXISTS gold_sales_monthly_shop (
    date_block_num INTEGER NOT NULL,
    shop_id INTEGER NOT NULL,
    receita_liquida NUMERIC(14,2) NOT NULL,
    unidades_liquidas NUMERIC(14,3) NOT NULL,
    itens_distintos INTEGER NOT NULL,
    PRIMARY KEY (date_block_num, shop_id),
    FOREIGN KEY (shop_id) REFERENCES silver_shops(shop_id)
);

CREATE OR REPLACE VIEW vw_gold_category_performance AS
SELECT
    c.item_category_id,
    c.item_category_name,
    SUM(s.receita_linha) AS receita_liquida,
    SUM(s.item_cnt_day) AS unidades_liquidas,
    SUM(
        CASE
            WHEN s.item_cnt_day < 0
            THEN ABS(s.item_cnt_day)
            ELSE 0
        END
    ) AS unidades_devolvidas,
    AVG(s.item_price) AS preco_medio
FROM silver_sales s
INNER JOIN silver_items i
    ON s.item_id = i.item_id
INNER JOIN silver_categories c
    ON i.item_category_id = c.item_category_id
GROUP BY
    c.item_category_id,
    c.item_category_name;