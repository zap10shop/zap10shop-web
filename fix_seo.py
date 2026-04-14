import re

with open("zap10shop/api/routers/seo.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add CSS for variant selectors in product page (lines ~245 area)
# Find the .footer line inside the product_page template
old_css_marker = '        .footer {{ border-top: 1px solid var(--border); padding: 2rem 1.5rem; text-align: center; font-size: 0.75rem; color: var(--text-secondary); }}\n    </style>\n</head>\n<body>\n    <header class="header">\n        <div class="header-inner">\n            <a href="{SITE_URL}" class="logo">Zap10<span>Shop</span></a>'

css_addition = '''        .footer {{ border-top: 1px solid var(--border); padding: 2rem 1.5rem; text-align: center; font-size: 0.75rem; color: var(--text-secondary); }}
        .variant-section {{ display: flex; flex-direction: column; gap: 0.75rem; margin-top: 0.5rem; }}
        .variant-group {{ display: flex; flex-direction: column; gap: 0.4rem; }}
        .variant-label {{ font-size: 0.75rem; font-weight: 600; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.05em; }}
        .size-options {{ display: flex; gap: 0.4rem; flex-wrap: wrap; }}
        .size-btn {{ padding: 0.4rem 0.8rem; border: 1px solid var(--border); border-radius: 8px; background: var(--surface); color: var(--text); font-size: 0.8rem; font-weight: 600; cursor: pointer; transition: all 0.15s; }}
        .size-btn:hover {{ border-color: var(--accent); color: var(--accent-light); }}
        .size-btn.selected {{ background: var(--accent); border-color: var(--accent); color: white; }}
        .color-options {{ display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }}
        .color-swatch {{ width: 28px; height: 28px; border-radius: 50%; border: 2px solid var(--border); cursor: pointer; transition: all 0.15s; position: relative; }}
        .color-swatch:hover {{ transform: scale(1.15); }}
        .color-swatch.selected {{ border-color: var(--accent-light); box-shadow: 0 0 0 2px var(--accent); }}
        .color-swatch.selected::after {{ content: ''; position: absolute; inset: 3px; border-radius: 50%; border: 2px solid white; }}
        .color-name {{ font-size: 0.8rem; color: var(--text-secondary); margin-left: 0.25rem; }}
    </style>
</head>
<body>
    <header class="header">
        <div class="header-inner">
            <a href="{SITE_URL}" class="logo">Zap10<span>Shop</span></a>'''

content = content.replace(old_css_marker, css_addition, 1)

# 2. Add variant HTML call after stock-badge
old_stock = "{f'<span class=\"stock-badge in-stock\">✅ Em estoque ({product.stock_quantity} un.)</span>' if product.stock_quantity > 0 else '<span class=\"stock-badge out-stock\">❌ Sem estoque</span>'}\n            <div class=\"desc\">"

new_stock = "{f'<span class=\"stock-badge in-stock\">✅ Em estoque ({product.stock_quantity} un.)</span>' if product.stock_quantity > 0 else '<span class=\"stock-badge out-stock\">❌ Sem estoque</span>'}\n            {{_render_variants(product)}}\n            <div class=\"desc\">"

content = content.replace(old_stock, new_stock, 1)

# 3. Add _render_variants helper before _esc
old_helper = 'def _esc(text: str) -> str:'

new_helper = '''def _render_variants(product) -> str:
    """Render size and color selector HTML for product detail page."""
    parts = []
    
    # Size selector
    if product.size:
        sizes = [s.strip() for s in product.size.split(',') if s.strip()]
        if len(sizes) > 1:
            btns = ''.join(
                f'<button type="button" class="size-btn{" selected" if i == 0 else ""}" onclick="selectSize(this)">{_esc(s)}</button>'
                for i, s in enumerate(sizes)
            )
            parts.append(f'<div class="variant-group"><span class="variant-label">Tamanho</span><div class="size-options">{btns}</div></div>')
        elif sizes:
            parts.append(f'<div class="variant-group"><span class="variant-label">Tamanho</span><div class="size-options"><span class="size-btn selected">{_esc(sizes[0])}</span></div></div>')
    
    # Color selector
    if product.color:
        colors = [c.strip() for c in product.color.split(',') if c.strip()]
        if len(colors) > 1:
            swatches = ''.join(
                f'<div class="color-swatch{" selected" if i == 0 else ""}" style="background: {_color_hex(c)};" title="{_esc(c)}" onclick="selectColor(this)"></div>'
                for i, c in enumerate(colors)
            )
            parts.append(f'<div class="variant-group"><span class="variant-label">Cor</span><div class="color-options">{swatches}<span class="color-name">{_esc(colors[0])}</span></div></div>')
        elif colors:
            parts.append(f'<div class="variant-group"><span class="variant-label">Cor</span><div class="color-options"><div class="color-swatch selected" style="background: {_color_hex(colors[0])};"></div><span class="color-name">{_esc(colors[0])}</span></div></div>')
    
    if not parts:
        return ''
    return f'<div class="variant-section">{"".join(parts)}</div>'


def _esc(text: str) -> str:'''

content = content.replace(old_helper, new_helper, 1)

# 4. Add JS for size/color selection before footer in product page
old_js = '''    <footer class="footer">© 2026 Zap10Shop — Todos os direitos reservados.</footer>
</body>
</html>"""

    return HTMLResponse(content=html)


# ── Storefront: Category Page'''

new_js = '''    <script>
        function selectSize(el) {{
            el.parentElement.querySelectorAll('.size-btn').forEach(b => b.classList.remove('selected'));
            el.classList.add('selected');
        }}
        function selectColor(el) {{
            el.parentElement.querySelectorAll('.color-swatch').forEach(s => s.classList.remove('selected'));
            el.classList.add('selected');
            const nameEl = el.parentElement.querySelector('.color-name');
            if (nameEl) nameEl.textContent = el.title;
        }}
    </script>

    <footer class="footer">© 2026 Zap10Shop — Todos os direitos reservados.</footer>
</body>
</html>"""

    return HTMLResponse(content=html)


# ── Storefront: Category Page'''

content = content.replace(old_js, new_js, 1)

with open("zap10shop/api/routers/seo.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Done - all changes applied successfully")
