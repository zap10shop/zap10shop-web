"""Completely rebuild seo.py with clean encoding - fix f-string issues."""

import re

filepath = 'zap10shop/api/routers/seo.py'

with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Clean up any remaining encoding artifacts
content = content.replace('\r\n', '\n')

# ── Fix 1: checkout_page - the problematic line with :,.2f format ──
# Replace: f"R$ {float(ci.product.price):,.2f}"
# With: f"R$ {price_formatted}" (pre-compute)

# We need to rewrite the items_html generation to not use :,.2f inside f-string
old_items = '''                items_html += f"""
                <div class="checkout-item">
                    <div class="item-info">
                        <h4>{_esc(ci.product.name)}</h4>
                        <span class="item-price">R$ {float(ci.product.price):,.2f}</span>
                    </div>'''

new_items = '''                price_fmt = f"R$ {float(ci.product.price):.2f}"
                items_html += f"""
                <div class="checkout-item">
                    <div class="item-info">
                        <h4>{_esc(ci.product.name)}</h4>
                        <span class="item-price">{price_fmt}</span>
                    </div>'''

if old_items in content:
    content = content.replace(old_items, new_items)
    print("Fixed checkout items price format")
else:
    print("WARNING: Could not find old_items pattern")

# ── Fix 2: The result_page function CSS braces conflict with .format() ──
# Replace _result_page with a function that uses % formatting instead
old_result_start = 'def _result_page(title, icon, message, color, link_text, link_url):'
old_result_end = '    return HTMLResponse(content=html)\n\n\n@router.get("/checkout/success")'

start_idx = content.find(old_result_start)
end_idx = content.find(old_result_end)

if start_idx >= 0 and end_idx >= 0:
    # Use string concatenation instead of f-string or .format()
    new_result = '''def _result_page(title, icon, message, color, link_text, link_url):
    css = """
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        :root {
            --bg: #0a0a0f; --surface: #14141f; --card: #1a1a2e;
            --border: #2a2a3e; --text: #f0f0f5; --text-secondary: #a0a0b5;
            --accent: #6c5ce7; --accent-light: #a29bfe;
            --radius: 12px;
        }
        body { font-family: 'Inter', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
        .result-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 3rem 2rem; text-align: center; max-width: 480px; }
        .result-icon { font-size: 4rem; margin-bottom: 1rem; }
        .result-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem; }
        .result-message { color: var(--text-secondary); line-height: 1.6; margin-bottom: 2rem; }
        .result-link { display: inline-block; padding: 0.8rem 2rem; background: var(--accent); color: white; border-radius: 999px; text-decoration: none; font-weight: 600; }
        .result-link:hover { background: var(--accent-light); }
    """
    body_html = (
        '<div class="result-card">'
        '<div class="result-icon">' + icon + '</div>'
        '<h1 class="result-title" style="color: ' + color + ';">' + title + '</h1>'
        '<p class="result-message">' + message + '</p>'
        '<a href="' + link_url + '" class="result-link">' + link_text + '</a>'
        '</div>'
    )
    html = (
        '<!DOCTYPE html><html lang="pt-BR"><head>'
        '<meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        '<title>' + title + ' &#8212; Zap10Shop</title>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">'
        '<style>' + css + '</style>'
        '</head><body>' + body_html + '</body></html>'
    )
    return HTMLResponse(content=html)


@router.get("/checkout/success")'''

    content = content[:start_idx] + new_result + content[end_idx + len(old_result_end):]
    print("Fixed _result_page function")
else:
    print(f"WARNING: start={start_idx}, end={end_idx}")

# Save with clean encoding
with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)

print("Done! File saved with clean encoding")
