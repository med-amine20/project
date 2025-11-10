# models.py
from sqlalchemy import (MetaData, Table, Column, Integer, Text, Numeric, DateTime, create_engine)
from sqlalchemy.sql import insert
import datetime
import json
import os
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/products_db")

metadata = MetaData()

products_table = Table(
    "products", metadata,
    Column("id", Integer, primary_key=True),
    Column("product_id", Text, unique=True),
    Column("category", Text),
    Column("title", Text),
    Column("brand", Text),
    Column("price", Numeric),
    Column("original_price", Numeric),
    Column("discount_pct", Numeric),
    Column("rating", Numeric),
    Column("reviews_count", Integer),
    Column("product_link", Text),
    Column("image_url", Text),
    Column("availability", Text),
    Column("scraped_at", DateTime)
)

def get_engine():
    return create_engine(DATABASE_URL, future=True)

def create_tables():
    engine = get_engine()
    metadata.create_all(engine)

def upsert_product(conn, product):
    # insert or update on conflict by product_id
    stmt = insert(products_table).values(
        product_id=product.get("product_id"),
        category=product.get("category"),
        title=product.get("title"),
        brand=product.get("brand"),
        price=product.get("price"),
        original_price=product.get("original_price"),
        discount_pct=product.get("discount_pct"),
        rating=product.get("rating"),
        reviews_count=product.get("reviews_count"),
        product_link=product.get("product_link"),
        image_url=product.get("image_url"),
        availability=product.get("availability"),
        scraped_at=product.get("scraped_at") or datetime.datetime.utcnow()
    ).on_conflict_do_update(
        index_elements=['product_id'],
        set_={
            "category": product.get("category"),
            "title": product.get("title"),
            "brand": product.get("brand"),
            "price": product.get("price"),
            "original_price": product.get("original_price"),
            "discount_pct": product.get("discount_pct"),
            "rating": product.get("rating"),
            "reviews_count": product.get("reviews_count"),
            "product_link": product.get("product_link"),
            "image_url": product.get("image_url"),
            "availability": product.get("availability"),
            "scraped_at": product.get("scraped_at") or datetime.datetime.utcnow()
        }
    )
    conn.execute(stmt)
