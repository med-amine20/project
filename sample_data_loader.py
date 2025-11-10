# sample_data_loader.py
import json
from models import get_engine, create_tables, products_table
from sqlalchemy import insert
import os
import datetime

def load_json_to_db(json_file):
    engine = get_engine()
    create_tables()
    with engine.begin() as conn:
        with open(json_file, 'r', encoding='utf-8') as f:
            items = json.load(f)
        for it in items:
            data = dict(it)
            data['scraped_at'] = data.get('scraped_at') or datetime.datetime.utcnow().isoformat()
            stmt = insert(products_table).values(
                product_id=data.get('product_id'),
                category=data.get('category'),
                title=data.get('title'),
                brand=data.get('brand'),
                price=data.get('price'),
                original_price=data.get('original_price'),
                discount_pct=data.get('discount_pct'),
                rating=data.get('rating'),
                reviews_count=data.get('reviews_count'),
                product_link=data.get('product_link'),
                image_url=data.get('image_url'),
                availability=data.get('availability'),
                scraped_at=data.get('scraped_at')
            ).on_conflict_do_nothing(index_elements=['product_id'])
            conn.execute(stmt)
    print("Loaded sample data.")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    args = p.parse_args()
    load_json_to_db(args.file)
