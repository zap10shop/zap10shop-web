"""Reset admin password to admin123."""
import sqlite3
from zap10shop.auth import hash_password

new_hash = hash_password("admin123")
print(f"New hash: {new_hash}")

conn = sqlite3.connect("zap10shop.db")
conn.execute("UPDATE users SET password_hash = ? WHERE email = ?", (new_hash, "admin@zap10shop.com"))
conn.commit()

# Verify
row = conn.execute("SELECT email, password_hash FROM users WHERE email = ?", ("admin@zap10shop.com",)).fetchone()
print(f"Updated: email={row[0]}, hash={row[1][:30]}...")

# Verify password matches
import bcrypt
ok = bcrypt.checkpw(b"admin123", row[1].encode())
print(f"Password check: {'OK' if ok else 'FAILED'}")

conn.close()
