"""Check available products per category for carousel selection."""
import os, sys
os.chdir(r"C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project")
sys.path.insert(0, ".")

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from zap10shop.models.product import Product, Category

db_path = "data.db"
engine = create_engine(f"sqlite:///{db_path}")

with Session(engine) as session:
    categories = session.query(Category).all()
    for cat in categories:
        products = session.query(Product).filter(
            Product.category_id == cat.id,
            Product.is_active == True
        ).order_by(Product.price.desc()).limit(5).all()
        
        print(f"\n📁 {cat.name} ({cat.slug}) - {session.query(Product).filter(Product.category_id == cat.id, Product.is_active == True).count()} products:")
        for p in products:
            print(f"  • {p.slug:50s} R${float(p.price):>8.2f}")
