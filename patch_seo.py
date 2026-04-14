"""Add COMPRAR AGORA button to all product cards in seo.py."""

filepath = "zap10shop/api/routers/seo.py"

with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# ── 1. Add CSS for btn-buy-now and product-card-wrapper ──
# Find the first occurrence of product-card CSS block (in category page)
css_addition = """        .product-card-wrapper {{ position: relative; }}
        .btn-buy-now {{
            position: absolute; top: 0.75rem; right: 0.75rem; z-index: 5;
            padding: 0.45rem 0.9rem; border: none; border-radius: 999px;
            background: linear-gradient(135deg, #00b894 0%, #00cec9 100%);
            color: white; font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
            letter-spacing: 0.05em; cursor: pointer; transition: all 0.2s;
            box-shadow: 0 2px 10px rgba(0,184,148,0.4);
            display: inline-flex; align-items: center; gap: 4px;
        }}
        .btn-buy-now:hover {{ transform: scale(1.05); box-shadow: 0 4px 15px rgba(0,184,148,0.6); }}
        .btn-buy-now:active {{ transform: scale(0.95); }}
"""

# Add after .product-card definition (only on first occurrence)
old_css = "        .product-card {{ display: block; background: var(--card);"
if old_css in content:
    content = content.replace(old_css, css_addition + old_css, 1)

# ── 2. Add buyNow JS function ──
# Find the closing </script> tag before </body> and inject buyNow before it
buyNow_js = """
        // ── Buy Now ──
        async function buyNow(productId, event) {
            event.stopPropagation();
            event.preventDefault();
            const btn = event.currentTarget;
            const orig = btn.innerHTML;
            btn.innerHTML = '⏳ Adicionando...';
            btn.disabled = true;
            try {
                const r = await fetch(`${window.location.origin}/api/v1/cart/add`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ product_id: productId, quantity: 1 }),
                });
                if (r.ok) {
                    btn.innerHTML = '✅ Adicionado!';
                    // Navigate to checkout
                    setTimeout(() => {
                        window.location.href = `${window.location.origin}/checkout`;
                    }, 500);
                } else {
                    const err = await r.json();
                    btn.innerHTML = '⚠️ ' + (err.detail || 'Erro');
                    setTimeout(() => { btn.innerHTML = orig; btn.disabled = false; }, 2000);
                }
            } catch (e) {
                btn.innerHTML = '⚠️ Erro';
                setTimeout(() => { btn.innerHTML = orig; btn.disabled = false; }, 2000);
            }
        }
"""

# Inject before the last </script> tag
content = content.replace("\n    </script>\n</body>", buyNow_js + "\n    </script>\n</body>")

# ── 3. Wrap product cards with wrapper + add button ──
# Category page cards (first occurrence)
old_card1 = '''        product_cards += f"""
        <a href="{SITE_URL}/produto/{p.slug}" class="product-card">
            <div class="card-image">
                <img src="{img_url}" alt="{_esc(p.name)}" loading="lazy" onerror="this.style.display='none'">
                {discount_badge}
            </div>
            <div class="card-info">
                <h3>{_esc(p.name)}</h3>
                <div class="price-row">
                    <span class="price">R$ {p.price:,.2f}</span>
                    {old_price}
                </div>
            </div>
        </a>"""'''

new_card1 = '''        product_cards += f"""
        <div class="product-card-wrapper">
        <a href="{SITE_URL}/produto/{p.slug}" class="product-card">
            <div class="card-image">
                <img src="{img_url}" alt="{_esc(p.name)}" loading="lazy" onerror="this.style.display='none'">
                {discount_badge}
            </div>
            <div class="card-info">
                <h3>{_esc(p.name)}</h3>
                <div class="price-row">
                    <span class="price">R$ {p.price:,.2f}</span>
                    {old_price}
                </div>
            </div>
        </a>
        <button class="btn-buy-now" onclick="buyNow('{p.id}', event)" {'disabled style="opacity:0.4;cursor:not-allowed;"' if p.stock_quantity <= 0 else ''}>
            {'🛒 Comprar' if p.stock_quantity > 0 else '⚠️ Esgotado'}
        </button>
        </div>"""'''

content = content.replace(old_card1, new_card1)

# Homepage carousel CTA cards (if different pattern exists)
# Also handle the homepage product cards
old_card2 = '''        <a href="{SITE_URL}/produto/{p.slug}" class="product-card" data-category="{cat_slug}">
            <div class="card-image">
                <img src="{img_url}" alt="{_esc(p.name)}" loading="lazy" onerror="this.style.display='none'">
                {discount_badge}
            </div>
            <div class="card-info">
                <h3>{_esc(p.name)}</h3>
                {size_tag}{color_tag}
                <div class="price-row">
                    <span class="price">R$ {p.price:,.2f}</span>
                    {old_price}
                </div>
            </div>
        </a>"""'''

new_card2 = '''        <div class="product-card-wrapper">
        <a href="{SITE_URL}/produto/{p.slug}" class="product-card" data-category="{cat_slug}">
            <div class="card-image">
                <img src="{img_url}" alt="{_esc(p.name)}" loading="lazy" onerror="this.style.display='none'">
                {discount_badge}
            </div>
            <div class="card-info">
                <h3>{_esc(p.name)}</h3>
                {size_tag}{color_tag}
                <div class="price-row">
                    <span class="price">R$ {p.price:,.2f}</span>
                    {old_price}
                </div>
            </div>
        </a>
        <button class="btn-buy-now" onclick="buyNow('{p.id}', event)" {'disabled style="opacity:0.4;cursor:not-allowed;"' if p.stock_quantity <= 0 else ''}>
            {'🛒 Comprar' if p.stock_quantity > 0 else '⚠️ Esgotado'}
        </button>
        </div>"""'''

content = content.replace(old_card2, new_card2)

with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)

print("Done! Added COMPRAR AGORA button to all product cards in seo.py")
