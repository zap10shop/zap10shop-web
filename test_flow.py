"""End-to-end test: cart + checkout + payment flow."""
import urllib.request
import json
import http.cookiejar

# Setup cookie jar
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

BASE = "http://127.0.0.1:8005"

# Step 1: Get a product
r = urllib.request.urlopen(f"{BASE}/api/v1/products?limit=1")
products = json.loads(r.read())
product_id = products["items"][0]["id"]
product_name = products["items"][0]["name"]
print(f"Product: {product_name[:40]}... ID: {product_id}")

# Step 2: Add to cart - check what endpoint exists
# Try different endpoint patterns
endpoints_to_try = [
    (f"{BASE}/api/v1/cart/add/{product_id}", "POST"),
    (f"{BASE}/api/v1/cart/", "POST"),  # body with product_id
]

for url, method in endpoints_to_try:
    try:
        data = json.dumps({"product_id": product_id, "quantity": 2}).encode()
        req = urllib.request.Request(url, method=method, headers={"Content-Type": "application/json"}, data=data)
        r = opener.open(req)
        cart_data = json.loads(r.read())
        print(f"Added to cart via {url}: {cart_data}")
        break
    except urllib.error.HTTPError as e:
        print(f"  {method} {url}: {e.code} - {e.read().decode()[:100]}")

# Step 3: Verify checkout page
r = opener.open(f"{BASE}/checkout")
content = r.read().decode("utf-8")
has_items = "checkout-item" in content
has_button = "Pagar com Mercado Pago" in content
has_empty = "empty-cart" in content
print(f"Checkout has items: {has_items}")
print(f"Checkout has pay button: {has_button}")
print(f"Checkout shows empty: {has_empty}")

# Step 4: Check cart content
r = opener.open(f"{BASE}/api/v1/cart/")
cart = json.loads(r.read())
print(f"Cart contents: {cart}")

print("\nTest complete!")
