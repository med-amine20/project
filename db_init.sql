-- db_init.sql
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product_id TEXT UNIQUE,
    category TEXT,
    title TEXT,
    brand TEXT,
    price NUMERIC,
    original_price NUMERIC,
    discount_pct NUMERIC,
    rating NUMERIC,
    reviews_count INTEGER,
    product_link TEXT,
    image_url TEXT,
    availability TEXT,
    scraped_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);
CREATE INDEX IF NOT EXISTS idx_products_discount ON products(discount_pct);
CREATE INDEX IF NOT EXISTS idx_products_rating ON products(rating);
