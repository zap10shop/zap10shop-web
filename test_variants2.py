import urllib.request
import json

# Get some product slugs
r = urllib.request.urlopen('http://localhost:8005/api/v1/products?limit=10')
data = json.loads(r.read())
items = data.get('items', data)[:10]

for p in items:
    slug = p['slug']
    r2 = urllib.request.urlopen(f'http://localhost:8005/produto/{slug}')
    html = r2.read().decode('utf-8')
    
    has_variant = '<div class="variant-section">' in html
    has_size = 'size-btn' in html
    has_color = 'color-swatch' in html
    has_js = 'selectSize' in html
    
    size_val = p.get('size', '')
    color_val = p.get('color', '')
    
    status = "OK" if (has_variant and has_js) else "FAIL"
    print(f"[{status}] {slug[:40]:40s} size={str(size_val):15s} color={str(color_val):15s}")
