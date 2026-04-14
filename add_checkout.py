"""Add checkout page to seo.py."""

filepath = "zap10shop/api/routers/seo.py"

with open(filepath, "r", encoding="utf-8", errors="replace") as f:
    content = f.read()

# Also add the needed imports
import_additions = '''from fastapi import Request
'''

# Check if Request is already imported
if "from fastapi import Request" not in content:
    content = content.replace(
        "from fastapi import APIRouter, Depends, HTTPException, Query",
        "from fastapi import APIRouter, Depends, HTTPException, Query, Request"
    )

# Add Cart imports
if "Cart" not in content:
    content = content.replace(
        "from zap10shop.models.product import Product, ProductImage, ProductReview, Category, ProductStatus, ProductVariant",
        "from zap10shop.models.product import Product, ProductImage, ProductReview, Category, ProductStatus, ProductVariant\nfrom zap10shop.models.cart import Cart, CartItem"
    )

# Add checkout page before _color_hex
checkout_code = '''
# ── Checkout page ──────────────────────────────────────────────────

@router.get("/checkout")
def checkout_page(request: Request, db: Session = Depends(get_db)):
    """Render checkout page with cart items."""
    cart_id = request.cookies.get("cart_id")
    cart = db.query(Cart).filter(Cart.id == cart_id).first() if cart_id else None

    items_html = ""
    total = 0.0
    count = 0
    if cart:
        for ci in cart.items:
            if ci.product and ci.product.status == ProductStatus.ACTIVE:
                subtotal = float(ci.product.price * ci.quantity)
                total += subtotal
                count += ci.quantity
                items_html += f"""
                <div class="checkout-item" data-item-id="{ci.id}">
                    <div class="item-info">
                        <h4>{_esc(ci.product.name)}</h4>
                        <span class="item-price">R$ {float(ci.product.price):,.2f}</span>
                    </div>
                    <div class="item-controls">
                        <button class="qty-btn" onclick="changeQty('{ci.id}', -1)">-</button>
                        <span class="qty">{ci.quantity}</span>
                        <button class="qty-btn" onclick="changeQty('{ci.id}', 1)">+</button>
                        <button class="remove-btn" onclick="removeItem('{ci.id}')">&times;</button>
                    </div>
                </div>"""

    count_word = "itens" if count != 1 else "item"

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Checkout \\u2014 Zap10Shop</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        :root {{
            --bg: #0a0a0f; --surface: #14141f; --card: #1a1a2e;
            --border: #2a2a3e; --text: #f0f0f5; --text-secondary: #a0a0b5;
            --accent: #6c5ce7; --accent-light: #a29bfe;
            --success: #00b894; --danger: #e17055;
            --gradient: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%);
            --radius: 12px;
        }}
        body {{ font-family: 'Inter', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }}
        .header {{ position: sticky; top: 0; z-index: 100; background: rgba(10,10,15,0.9); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); }}
        .header-inner {{ max-width: 800px; margin: 0 auto; padding: 1rem 1.5rem; display: flex; align-items: center; justify-content: space-between; }}
        .logo {{ font-size: 1.3rem; font-weight: 800; background: var(--gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
        .back-link {{ font-size: 0.85rem; color: var(--text-secondary); }}
        .back-link:hover {{ color: var(--accent-light); }}
        .checkout-container {{ max-width: 800px; margin: 0 auto; padding: 2rem 1.5rem 4rem; }}
        .checkout-title {{ font-size: 1.5rem; font-weight: 700; margin-bottom: 1.5rem; }}
        .checkout-items {{ display: flex; flex-direction: column; gap: 1rem; margin-bottom: 2rem; }}
        .checkout-item {{ display: flex; justify-content: space-between; align-items: center; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 1rem; flex-wrap: wrap; gap: 0.5rem; }}
        .item-info h4 {{ font-size: 0.9rem; font-weight: 600; }}
        .item-price {{ font-size: 0.85rem; color: var(--accent-light); font-weight: 600; }}
        .item-controls {{ display: flex; align-items: center; gap: 0.5rem; }}
        .qty-btn {{ width: 28px; height: 28px; border: 1px solid var(--border); border-radius: 6px; background: var(--surface); color: var(--text); font-size: 1rem; cursor: pointer; display: flex; align-items: center; justify-content: center; }}
        .qty-btn:hover {{ border-color: var(--accent); }}
        .qty {{ font-size: 0.9rem; font-weight: 600; min-width: 20px; text-align: center; }}
        .remove-btn {{ background: none; border: none; color: var(--danger); font-size: 1.2rem; cursor: pointer; padding: 4px 8px; border-radius: 6px; }}
        .remove-btn:hover {{ background: rgba(225,112,85,0.15); }}
        .checkout-total {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem; text-align: center; }}
        .total-label {{ font-size: 0.85rem; color: var(--text-secondary); }}
        .total-value {{ font-size: 2rem; font-weight: 800; color: var(--accent-light); margin: 0.5rem 0; }}
        .btn-finish {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 1rem 3rem; border: none; border-radius: 999px; background: var(--gradient); color: white; font-size: 1.1rem; font-weight: 700; cursor: pointer; transition: all 0.2s; margin-top: 1rem; }}
        .btn-finish:hover {{ transform: translateY(-2px); box-shadow: 0 8px 25px rgba(108,92,231,0.4); }}
        .empty-cart {{ text-align: center; padding: 4rem 2rem; }}
        .empty-cart .icon {{ font-size: 3rem; margin-bottom: 1rem; }}
        .empty-cart p {{ color: var(--text-secondary); }}
        .empty-cart a {{ color: var(--accent-light); text-decoration: underline; }}
    </style>
</head>
<body>
    <header class="header">
        <div class="header-inner">
            <a href="{SITE_URL}" class="logo">Zap10Shop</a>
            <a href="{SITE_URL}" class="back-link">&larr; Continuar comprando</a>
        </div>
    </header>
    <div class="checkout-container">
        <h1 class="checkout-title">Seu Carrinho ({count} {count_word})</h1>
        {"<div class=\\"checkout-items\\">" + items_html + "</div>" if items_html else ""}
        {f"""
        <div class="checkout-total">
            <div class="total-label">Total</div>
            <div class="total-value">R$ {total:,.2f}</div>
            <button class="btn-finish" onclick="finishOrder()">Finalizar Pedido via WhatsApp</button>
        </div>
        """ if items_html else """
        <div class="empty-cart">
            <div class="icon">&#128722;</div>
            <p>Seu carrinho est&aacute; vazio.</p>
            <p><a href="/">Voltar &agrave; loja</a></p>
        </div>
        ""}
    </div>
    <script>
        const SITE = "{SITE_URL}";
        async function changeQty(itemId, delta) {{
            try {{
                const cart = await fetch(`${{SITE}}/api/v1/cart`).then(r => r.json());
                const item = cart.items.find(i => i.id === itemId);
                if (!item) return;
                const newQty = item.quantity + delta;
                const r = await fetch(`${{SITE}}/api/v1/cart/update/${{itemId}}`, {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{ quantity: Math.max(0, newQty) }}),
                }});
                if (r.ok) location.reload();
            }} catch (e) {{}}
        }}
        async function removeItem(itemId) {{
            try {{
                const r = await fetch(`${{SITE}}/api/v1/cart/remove/${{itemId}}`, {{ method: "DELETE" }});
                if (r.ok) location.reload();
            }} catch (e) {{}}
        }}
        async function finishOrder() {{
            try {{
                const cart = await fetch(`${{SITE}}/api/v1/cart`).then(r => r.json());
                if (!cart.items || !cart.items.length) return alert("Carrinho vazio!");
                let msg = "\\U0001F6D2 *Novo Pedido - Zap10Shop*\\n\\n";
                cart.items.forEach(i => {{
                    msg += `\\u2022 ${{i.product_name}} x${{i.quantity}} \\u2014 R$ ${{i.subtotal.toFixed(2)}}\\n`;
                }});
                msg += `\\n\\U0001F4B0 *Total: R$ ${{cart.total.toFixed(2)}}*`;
                window.open(`https://wa.me/5500000000000?text=${{encodeURIComponent(msg)}}`, "_blank");
            }} catch (e) {{ alert("Erro ao finalizar pedido"); }}
        }}
    </script>
</body>
</html>"""

    return HTMLResponse(content=html)


'''

# Insert before _color_hex
target = "def _color_hex(name: str) -> str:"
if target in content:
    content = content.replace(target, checkout_code + "\n" + target)
else:
    print("ERROR: Could not find _color_hex function")
    exit(1)

with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)

print("Done! Added checkout page to seo.py")
