"""Fix buyNow function across all storefront pages."""

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The correct buyNow script with f-string double-escaping
buynow_script = """    <script>
    async function buyNow(productId, event) {{
        if (event) event.preventDefault();
        try {{
            const r = await fetch(`${{SITE_URL}}/api/v1/cart/add`, {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ product_id: productId, quantity: 1 }}),
                credentials: 'include',
            }});
            if (r.ok) {{
                window.location.href = `${{SITE_URL}}/checkout`;
            }} else {{
                const err = await r.json();
                alert('Erro: ' + (err.detail || 'Nao foi possivel adicionar ao carrinho'));
            }}
        }} catch (e) {{
            alert('Erro de conexao');
        }}
    }}
    </script>
"""

# Step 1: Fix the broken buyNow in homepage (replace single braces with double braces)
home_start = content.find('def homepage(')
checkout_start = content.find('def checkout_page(')

# Find and replace the broken script
broken_script = content[54185:54929]  # From previous analysis
content = content.replace(broken_script, buynow_script.strip())
print("Fixed broken buyNow in homepage")

# Step 2: Add buyNow to product_page
product_start = content.find('def product_page(')
category_start = content.find('def category_page(')
product_section = content[product_start:category_start]

if 'function buyNow' not in product_section:
    # Find </body> in product_page
    body_pos = product_section.rfind('</body>')
    if body_pos >= 0:
        abs_body = product_start + body_pos
        content = content[:abs_body] + '\n' + buynow_script + '\n' + content[abs_body:]
        print("Added buyNow to product_page")

# Step 3: Add buyNow to category_page  
category_start = content.find('def category_page(')
homepage_start = content.find('def homepage(')
category_section = content[category_start:homepage_start]

if 'function buyNow' not in category_section:
    body_pos = category_section.rfind('</body>')
    if body_pos >= 0:
        abs_body = category_start + body_pos
        content = content[:abs_body] + '\n' + buynow_script + '\n' + content[abs_body:]
        print("Added buyNow to category_page")

# Write back
with open('zap10shop/api/routers/seo.py', 'w', encoding='utf-8') as f:
    f.write(content)

# Verify syntax
import ast
try:
    ast.parse(content)
    print("Syntax OK!")
except SyntaxError as e:
    print(f"Syntax error: {e}")
    lines = content.split('\n')
    line_num = e.lineno
    for i in range(max(0, line_num - 3), min(len(lines), line_num + 3)):
        print(f"  {i+1}: {lines[i]}")
