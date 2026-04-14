"""List all featured products from the database and help manage the carousel selection."""
import os
import sys

os.chdir(r"C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project")
sys.path.insert(0, ".")

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from zap10shop.models.product import Product, Category

# Find the database file
db_path = "data.db"
if not os.path.exists(db_path):
    # Try to find it
    for root, dirs, files in os.walk("."):
        for f in files:
            if f.endswith(".db"):
                db_path = os.path.join(root, f)
                break

engine = create_engine(f"sqlite:///{db_path}")

with Session(engine) as session:
    featured = session.query(Product).filter(Product.is_featured == True).all()
    print(f"Total featured products: {len(featured)}\n")
    print(f"{'#':>3} {'Name':<45} {'Category':<15} {'Price':>10} {'Size':<12} {'Color'}")
    print("-" * 120)
    for i, p in enumerate(featured):
        cat = session.query(Category).filter(Category.id == p.category_id).first()
        cat_name = cat.name if cat else "—"
        print(f"{i+1:3d}. {p.name[:44]:<45} {cat_name:<15} R${float(p.price):>8.2f}  {str(p.size or ''):12} {p.color or ''}")
    
    print(f"\n{'='*120}")
    print("Currently showing in carousel (first 10):")
    for i, p in enumerate(featured[:10]):
        print(f"  {i+1}. {p.name} (R${float(p.price):.2f})")
