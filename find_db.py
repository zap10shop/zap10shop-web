import os, sqlite3

# Find all .db files
for root, dirs, files in os.walk("C:\\Users\\paulo\\.accio\\accounts\\1727450019\\agents\\DID-F456DA-2B0D4C\\project"):
    for f in files:
        if f.endswith('.db'):
            path = os.path.join(root, f)
            try:
                conn = sqlite3.connect(path)
                tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                table_names = [r[0] for r in tables]
                print(f"[{len(table_names)} tables] {path}")
                if 'products' in table_names:
                    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
                    print(f"  -> products: {count}")
                conn.close()
            except Exception as e:
                print(f"[ERROR] {path}: {e}")
