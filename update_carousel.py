"""Update carousel: select 10 diverse products - 1-2 per category."""
import sqlite3

conn = sqlite3.connect("zap10shop.db")

# Target: 10 products, distributed across all 7 categories
# Selection strategy: mix of high/mid/low price for visual diversity
selected_slugs = [
    # Eletrônicos (2)
    "monitor-portatil-ips",           # R$1233 - high ticket anchor
    "fone-bluetooth-tws-pro",         # ~R$190 - popular
    # Moda (2)
    "tenis-esportivo-casual",         # R$329 - fashion
    "camiseta-algodao-premium",       # affordable fashion
    # Casa & Decoração (1)
    "edredom-lisos",                  # R$325 - home
    # Beleza & Saúde (1)
    "kit-skincare-rotina-noturna",    # R$150 - beauty
    # Pets (1)
    "cama-pet-retangular",            # R$242 - pets
    # Esportes & Fitness (1)
    "bicicleta-ergometrica-bluetooth",# R$675 - fitness
    # Brinquedos (2)
    "drone-acrobatico",               # R$448 - exciting toy
    "lego-alternativo-castelo",       # R$108 - creative toy
]

# Un-feature all
conn.execute("UPDATE products SET is_featured = 0")

# Feature selected
found = []
not_found = []
for slug in selected_slugs:
    result = conn.execute("UPDATE products SET is_featured = 1 WHERE slug = ?", (slug,))
    if result.rowcount > 0:
        p = conn.execute("SELECT name, price FROM products WHERE slug = ?", (slug,)).fetchone()
        found.append((slug, p[0], p[1]))
    else:
        not_found.append(slug)

conn.commit()
conn.close()

print(f"Featured {len(found)} products:")
for slug, name, price in found:
    print(f"  + {name[:50]:50s} R${price:>8.2f}  ({slug})")

if not_found:
    print(f"\nNot found ({len(not_found)}):")
    for s in not_found:
        print(f"  - {s}")

print("\nRefresh http://localhost:8005/ to see the new carousel!")
