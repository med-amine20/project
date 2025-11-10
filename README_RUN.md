1. Créer une base Postgres:
   createdb products_db
   psql -c "CREATE USER postgres WITH PASSWORD 'password'; GRANT ALL PRIVILEGES ON DATABASE products_db TO postgres;"

2. Installer dépendances:
   pip install -r requirements.txt

3. Initialiser la table:
   psql products_db -f db_init.sql

4. Scraper (exemple):
   - créer urls.txt avec 5-10 URLs produit (1 par ligne)
   - python scraper.py --urls urls.txt --out sample_products.json

5. Charger les données:
   export DATABASE_URL="postgresql://postgres:password@localhost:5432/products_db"
   python sample_data_loader.py --file sample_products.json

6. Lancer l'API:
   uvicorn api:app --reload --port 8000
   Open http://127.0.0.1:8000/docs for interactive OpenAPI UI.

7. Exemple de requête:
   GET http://127.0.0.1:8000/products?category=Electronics&min_price=10&max_price=100&min_rating=4&page=1&per_page=20

8. Best deals:
   GET http://127.0.0.1:8000/best-deals?limit=10&min_rating=4&min_reviews=20
