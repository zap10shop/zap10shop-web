import sqlite3, os

db_path = "zap10shop.db"
if not os.path.exists(db_path):
    print(f"Database not found at {os.getcwd()}")
    # search
    for root, dirs, files in os.walk("C:\\Users\\paulo\\.accio\\accounts\\1727450019\\agents\\DID-F456DA-2B0D4C\\project"):
        for f in files:
            if f == "zap10shop.db":
                db_path = os.path.join(root, f)
                break

print(f"Using: {db_path}")
conn = sqlite3.connect(db_path)
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print(f"Tables: {[r[0] for r in tables]}")

# Categories
cats = conn.execute("SELECT id, name, slug FROM categories").fetchall()
print(f"\nCategories ({len(cats)}):")
for c in cats:
    print(f"  {c[0]}: {c[1]} ({c[2]})")

# Products per category
cat_counts = conn.execute("""
    SELECT p.category_id, c.name, COUNT(*) as cnt
    FROM products p JOIN categories c ON p.category_id = c.id
    GROUP BY p.category_id
""").fetchall()
print(f"\nProducts per category:")
for cat_id, cat_name, cnt in cat_counts:
    print(f"  {cat_name}: {cnt}")

# Sample products per category
print("\nSample products by category:")
for cat_id, cat_name, cnt in cat_counts:
    products = conn.execute("""
        SELECT name, price, slug, is_featured FROM products
        WHERE category_id = ?
        ORDER BY is_featured DESC, price DESC LIMIT 3
    """, (cat_id,)).fetchall()
    print(f"\n  {cat_name}:")
    for p in products:
        star = "[F]" if p[3] else "   "
        name = p[0][:50]
        print(f"    {star} {name:50s} R${p[1]:>8.2f}  ({p[2]})")
