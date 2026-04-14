"""Rewrite checkout_page function completely."""
import ast

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find function boundaries
checkout_start = content.find('def checkout_page(')
result_start = content.find('def _result_page(')

if checkout_start < 0 or result_start < 0:
    print(f"Cannot find markers: checkout_start={checkout_start}, result_start={result_start}")
    exit(1)

# New checkout_page function
new_function = '''def checkout_page(request: Request):
    """Checkout page with Mercado Pago integration."""
    cart_id = request.cookies.get("cart_id")

    items_html = ""
    total = 0.0
    count = 0

    if cart_id:
        db = SessionLocal()
        try:
            cart_items = db.query(CartItem).filter(CartItem.cart_id == cart_id).all()
            for item in cart_items:
                product = db.query(Product).filter(Product.id == item.product_id).first()
                if product:
                    price = float(product.price) if product.price else 0.0
                    subtotal = price * item.quantity
                    total += subtotal
                    count += item.quantity

                    img = product.image_url or "/assets/img/placeholder.jpg"
                    if not img.startswith("http") and not img.startswith("/"):
                        img = "/assets/img/" + img

                    price_fmt = f"R$ {price:,.2f}"
                    sub_fmt = f"R$ {subtotal:,.2f}"
                    qty = item.quantity

                    items_html += f"""
                    <div class="checkout-item" data-id="{product.id}">
                        <img src="{img}" alt="{product.title}" />
                        <div class="item-info">
                            <h4>{product.title}</h4>
                            <div class="item-price">{price_fmt} &times; {qty}</div>
                            <div class="item-subtotal">Subtotal: {sub_fmt}</div>
                            <div class="item-actions">
                                <button class="btn-qty" onclick="changeQty({product.id}, {qty - 1})">-</button>
                                <span>{qty}</span>
                                <button class="btn-qty" onclick="changeQty({product.id}, {qty + 1})">+</button>
                                <button class="remove-btn" onclick="removeItem({product.id})">&times;</button>
                            </div>
                        </div>
                    </div>"""
        finally:
            db.close()

    count_word = "itens" if count != 1 else "item"
    total_formatted = f"R$ {total:,.2f}"

    # Pre-compute conditional sections outside the main f-string
    if items_html:
        items_section = '<div class="checkout-items">' + items_html + '</div>'
        checkout_section = (
            '<div class="checkout-total">'
            '  <div class="total-label">Total</div>'
            f'  <div class="total-value">{total_formatted}</div>'
            '  <button class="btn-mp" id="btnPay" onclick="payWithMP()">'
            '    <svg width="20" height="20" viewBox="0 0 24 24" fill="white">'
            '    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>'
            '    </svg>'
            '    Pagar com Mercado Pago'
            '  </button>'
            '  <div class="payment-methods">'
            '    <span>&#128179; PIX</span>'
            '    <span>&#128184; Boleto</span>'
            '    <span>&#128179; Cart&atilde;o</span>'
            '  </div>'
            '</div>'
        )
    else:
        items_section = ''
        checkout_section = (
            '<div class="empty-cart">'
            '  <div class="icon">&#128722;</div>'
            '  <p>Seu carrinho est&aacute; vazio.</p>'
            '  <p><a href="/">Voltar &agrave; loja</a></p>'
            '</div>'
        )

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Checkout - Zap10Shop</title>
    <meta name="description" content="Finalize sua compra com seguran&ccedil;a via Mercado Pago. PIX, Boleto ou Cart&atilde;o." />
    <link rel="canonical" href="{SITE_URL}/checkout" />
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: #0a0a1a; color: #e2e8f0; font-family: system-ui, sans-serif; min-height: 100vh; }}
        .header {{ background: #0f0f2a; border-bottom: 1px solid rgba(99,102,241,0.2); padding: 1rem 2rem; }}
        .header-inner {{ max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }}
        .logo {{ font-size: 1.5rem; font-weight: 800; background: linear-gradient(135deg, #8b5cf6, #06b6d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-decoration: none; }}
        .back-link {{ color: #a5b4fc; text-decoration: none; font-size: 0.9rem; }}
        .checkout-container {{ max-width: 800px; margin: 2rem auto; padding: 0 1.5rem; }}
        .checkout-title {{ font-size: 1.8rem; margin-bottom: 1.5rem; }}
        .checkout-items {{ display: flex; flex-direction: column; gap: 1rem; margin-bottom: 2rem; }}
        .checkout-item {{ display: flex; gap: 1rem; background: #14142a; border: 1px solid rgba(99,102,241,0.2); border-radius: 12px; padding: 1rem; }}
        .checkout-item img {{ width: 80px; height: 80px; object-fit: cover; border-radius: 8px; }}
        .item-info {{ flex: 1; }}
        .item-info h4 {{ font-size: 1rem; margin-bottom: 0.5rem; }}
        .item-price {{ color: #a5b4fc; font-size: 0.9rem; }}
        .item-subtotal {{ color: #94a3b8; font-size: 0.85rem; margin-top: 0.25rem; }}
        .item-actions {{ display: flex; gap: 0.5rem; align-items: center; margin-top: 0.75rem; }}
        .btn-qty {{ background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 0.25rem 0.75rem; border-radius: 6px; cursor: pointer; font-size: 1rem; }}
        .remove-btn {{ background: transparent; border: none; color: #f87171; cursor: pointer; font-size: 1.2rem; margin-left: 0.5rem; }}
        .checkout-total {{ background: #14142a; border: 1px solid rgba(99,102,241,0.3); border-radius: 16px; padding: 1.5rem; text-align: center; }}
        .total-label {{ font-size: 1.1rem; color: #94a3b8; margin-bottom: 0.5rem; }}
        .total-value {{ font-size: 2rem; font-weight: 800; color: #34d399; margin-bottom: 1.5rem; }}
        .btn-mp {{ background: #009ee3; color: white; border: none; padding: 1rem 2rem; border-radius: 12px; font-size: 1.1rem; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 0.5rem; transition: all 0.2s; }}
        .btn-mp:hover {{ background: #007bb5; transform: translateY(-2px); }}
        .payment-methods {{ margin-top: 1rem; display: flex; gap: 1rem; justify-content: center; color: #94a3b8; font-size: 0.9rem; }}
        .empty-cart {{ text-align: center; padding: 3rem; background: #14142a; border-radius: 16px; }}
        .empty-cart .icon {{ font-size: 4rem; margin-bottom: 1rem; }}
        .empty-cart a {{ color: #8b5cf6; text-decoration: none; }}
        .overlay {{ position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 999; }}
        .spinner-box {{ text-align: center; }}
        .spin {{ width: 40px; height: 40px; border: 4px solid rgba(139,92,246,0.3); border-top-color: #8b5cf6; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 1rem; }}
        @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    </style>
</head>
<body>
    <header class="header">
        <div class="header-inner">
            <a href="{SITE_URL}" class="logo">&#9889; Zap10Shop</a>
            <a href="{SITE_URL}" class="back-link">&larr; Continuar comprando</a>
        </div>
    </header>
    <main class="checkout-container">
        <h1 class="checkout-title">Seu Carrinho ({count} {count_word})</h1>
        {items_section}
        {checkout_section}
    </main>
    <div class="overlay" id="overlay" style="display:none;">
        <div class="spinner-box">
            <div class="spin"></div>
            <p>Gerando link de pagamento...</p>
        </div>
    </div>
    <script>
        const SITE = "{SITE_URL}";
        async function changeQty(id, delta) {{
            try {{
                const cart = await fetch(`${{SITE}}/api/v1/cart`).then(r => r.json());
                const item = cart.items.find(i => i.id === id);
                if (!item) return;
                const r = await fetch(`${{SITE}}/api/v1/cart/update/${{id}}`, {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{ quantity: Math.max(0, item.quantity + delta) }}),
                }});
                if (r.ok) location.reload();
            }} catch (e) {{}}
        }}
        async function removeItem(id) {{
            try {{
                const r = await fetch(`${{SITE}}/api/v1/cart/remove/${{id}}`, {{ method: "DELETE" }});
                if (r.ok) location.reload();
            }} catch (e) {{}}
        }}
        async function payWithMP() {{
            const btn = document.getElementById('btnPay');
            const overlay = document.getElementById('overlay');
            btn.disabled = true;
            overlay.style.display = 'flex';
            try {{
                const r1 = await fetch(`${{SITE}}/api/v1/payments/create-order-from-cart`, {{ method: "POST" }});
                if (!r1.ok) throw new Error('Erro ao criar pedido');
                const orderData = await r1.json();
                const orderId = orderData.order_id;
                const r2 = await fetch(`${{SITE}}/api/v1/payments/create-preference/${{orderId}}`, {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{}}),
                }});
                if (!r2.ok) throw new Error('Erro ao gerar pagamento');
                const mpData = await r2.json();
                const mpUrl = mpData.init_point || mpData.sandbox_init_point;
                if (mpUrl) {{ window.location.href = mpUrl; }}
                else {{ throw new Error('URL de pagamento n&atilde;o retornada'); }}
            }} catch (err) {{
                overlay.style.display = 'none';
                btn.disabled = false;
                alert('Erro: ' + err.message);
            }}
        }}
    </script>
</body>
</html>"""

    return HTMLResponse(content=html)


'''

# Replace the function
new_content = content[:checkout_start] + new_function + content[result_start:]

with open('zap10shop/api/routers/seo.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print(f"Replaced checkout_page function")
print(f"Original length: {len(content)}, New length: {len(new_content)}")

# Verify
try:
    ast.parse(open('zap10shop/api/routers/seo.py', encoding='utf-8').read())
    print("Syntax is valid!")
except SyntaxError as e:
    print(f"Syntax error: {e}")
