"""Add buyNow JavaScript function to all three storefront pages (with proper f-string escaping)."""

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The buyNow function with f-string escaping (double braces for template variables)
buynow_script = """
    <script>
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

# Also need to add SITE_URL to pages that don't have it
site_url_decl = 'const SITE_URL = "{SITE_URL}";\n'

# Find all page functions that need buyNow
page_funcs = ['def category_page(', 'def homepage_page(', 'def product_detail_page(']

# Find actual function names
for func_marker in page_funcs:
    func_start = content.find(func_marker)
    if func_start < 0:
        print(f"Function not found: {func_marker}")
        continue

    # Find the next function definition
    next_func = len(content)
    for other in page_funcs + ['def checkout_page(']:
        idx = content.find(other, func_start + 1)
        if 0 < idx < next_func:
            next_func = idx

    func_section = content[func_start:next_func]

    # Check if buyNow already exists
    if 'function buyNow' in func_section:
        print(f"buyNow already exists in {func_marker}")
        continue

    # Find the </body> tag within this function
    body_end_rel = func_section.rfind('</body>')
    if body_end_rel < 0:
        print(f"No </body> found in {func_marker}")
        continue

    abs_body_end = func_start + body_end_rel

    # Check if SITE_URL is already declared as const in the page
    if 'const SITE_URL' not in func_section:
        # Need to add SITE_URL declaration too
        inject = site_url_decl + buynow_script
    else:
        inject = buynow_script

    # Inject before </body>
    content = content[:abs_body_end] + inject + '\n' + content[abs_body_end:]
    print(f"Added buyNow to {func_marker}")

# Write back
with open('zap10shop/api/routers/seo.py', 'w', encoding='utf-8') as f:
    f.write(content)

# Verify syntax
import ast
try:
    ast.parse(content)
    print("Syntax OK")
except SyntaxError as e:
    print(f"Syntax error: {e}")
    # Show context around error
    lines = content.split('\n')
    error_line = e.lineno
    for i in range(max(0, error_line - 5), min(len(lines), error_line + 5)):
        print(f"  {i+1}: {lines[i]}")
