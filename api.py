# api.py
"""
Run: uvicorn api:app --reload --port 8000
Make sure DATABASE_URL env var is set (postgresql://user:pass@host:port/dbname)
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session
import os
import math
import datetime
import json
from models import products_table, get_engine

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/products_db")
engine = create_engine(DATABASE_URL, future=True)

app = FastAPI(title="Products API", version="1.0")

class ProductOut(BaseModel):
    product_id: Optional[str]
    category: Optional[str]
    title: Optional[str]
    brand: Optional[str]
    price: Optional[float]
    original_price: Optional[float]
    discount_pct: Optional[float]
    rating: Optional[float]
    reviews_count: Optional[int]
    product_link: Optional[str]
    image_url: Optional[str]
    availability: Optional[str]
    scraped_at: Optional[datetime.datetime]

@app.get("/products", response_model=List[ProductOut])
def list_products(
    category: Optional[str] = None,
    brand: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    min_discount: Optional[float] = None,
    sort: Optional[str] = Query(None, description="price_asc|price_desc|rating_desc|discount_desc"),
    page: int = 1,
    per_page: int = 20
):
    if page < 1: page = 1
    if per_page < 1 or per_page > 200: per_page = 20

    with Session(engine) as session:
        q = products_table.select()
        # filters
        if category:
            q = q.where(products_table.c.category.ilike(f"%{category}%"))
        if brand:
            q = q.where(products_table.c.brand.ilike(f"%{brand}%"))
        if min_price is not None:
            q = q.where(products_table.c.price >= min_price)
        if max_price is not None:
            q = q.where(products_table.c.price <= max_price)
        if min_rating is not None:
            q = q.where(products_table.c.rating >= min_rating)
        if min_discount is not None:
            q = q.where(products_table.c.discount_pct >= min_discount)

        # sorting
        if sort == "price_asc":
            q = q.order_by(products_table.c.price.asc().nulls_last())
        elif sort == "price_desc":
            q = q.order_by(products_table.c.price.desc().nulls_last())
        elif sort == "rating_desc":
            q = q.order_by(products_table.c.rating.desc().nulls_last())
        elif sort == "discount_desc":
            q = q.order_by(products_table.c.discount_pct.desc().nulls_last())
        else:
            q = q.order_by(products_table.c.id.desc())

        total = session.execute(select([text("count(1)")]).select_from(q.subquery())).scalar_one()
        offset = (page - 1) * per_page
        q = q.limit(per_page).offset(offset)

        rows = session.execute(q).mappings().all()
        return [dict(r) for r in rows]

@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: str):
    with Session(engine) as session:
        q = products_table.select().where(products_table.c.product_id == product_id)
        r = session.execute(q).mappings().first()
        if not r:
            raise HTTPException(status_code=404, detail="Product not found")
        return dict(r)

@app.get("/categories", response_model=List[str])
def get_categories(limit: int = 100):
    with Session(engine) as session:
        q = select(products_table.c.category).distinct().limit(limit)
        rows = session.execute(q).scalars().all()
        return [r for r in rows if r]

@app.get("/brands", response_model=List[str])
def get_brands(limit: int = 100):
    with Session(engine) as session:
        q = select(products_table.c.brand).distinct().limit(limit)
        rows = session.execute(q).scalars().all()
        return [r for r in rows if r]

@app.get("/best-deals", response_model=List[ProductOut])
def best_deals(limit: int = 20, min_rating: float = 3.5, min_reviews: int = 10):
    """
    Score = discount_pct * rating * log(1 + reviews_count)
    Returns top products by score where rating >= min_rating and reviews_count >= min_reviews
    """
    import math
    with Session(engine) as session:
        q = products_table.select().where(
            products_table.c.rating >= min_rating,
            products_table.c.reviews_count >= min_reviews,
            products_table.c.discount_pct != None
        )
        rows = session.execute(q).mappings().all()
        scored = []
        for r in rows:
            discount = float(r['discount_pct']) if r['discount_pct'] is not None else 0.0
            rating = float(r['rating']) if r['rating'] is not None else 0.0
            reviews = int(r['reviews_count']) if r['reviews_count'] is not None else 0
            score = discount * rating * math.log(1 + reviews)
            scored.append((score, r))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [dict(r) for _, r in scored[:limit]]
        return top
