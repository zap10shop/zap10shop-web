"""Rewrite checkout page in seo.py to use Mercado Pago instead of WhatsApp."""

filepath = "zap10shop/api/routers/seo.py"

with open(filepath, "r", encoding="utf-8", errors="replace") as f:
    content = f.read()

# ── 1. Replace the checkout page body (from checkout_page function to _color_hex) ──

# Find the start and end markers
start_marker = "def checkout_page(request: Request, db: Session = Depends(get_db)):"
end_marker = "\ndef _color_hex(name: str) -> str:"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx < 0 or end_idx < 0:
    print(f"ERROR: start={start_idx}, end={end_idx}")
    exit(1)

new_checkout = '''def checkout_page(request: Request, db: Session = Depends(get_db)):
    """Render checkout page with cart items and Mercado Pago integration."""
    cart_id = request.cookies.get("cart_id")
    cart = db.query(Cart).filter(Cart.id == cart_id).first() if cart_id else None

    items_html = ""
    total = 0.0
    count = 0
    if cart:
        for ci in cart.items:
            if ci.product and ci.product.status == ProductStatus.ACTIVE:
                subtotal = float(ci.product.price) * ci.quantity
                total += subtotal
                count += ci.quantity
                items_html += f"""
                <div class="checkout-item">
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
    total_formatted = f"R$ {total:,.2f}"

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Checkout &#8212; Zap10Shop</title>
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
        .btn-mp {{
            display: inline-flex; align-items: center; justify-content: center; gap: 10px;
            padding: 1rem 3rem; border: none; border-radius: 999px;
            background: linear-gradient(135deg, #00b4ea 0%, #009ee3 100%);
            color: white; font-size: 1.1rem; font-weight: 700;
            cursor: pointer; transition: all 0.2s; margin-top: 1rem;
        }}
        .btn-mp:hover {{ transform: translateY(-2px); box-shadow: 0 8px 25px rgba(0,158,227,0.4); }}
        .btn-mp:active {{ transform: scale(0.97); }}
        .btn-mp:disabled {{ opacity: 0.5; cursor: not-allowed; transform: none; }}
        .payment-methods {{ display: flex; justify-content: center; gap: 1.5rem; margin-top: 1rem; font-size: 0.8rem; color: var(--text-secondary); }}
        .payment-methods span {{ display: flex; align-items: center; gap: 4px; }}
        .empty-cart {{ text-align: center; padding: 4rem 2rem; }}
        .empty-cart .icon {{ font-size: 3rem; margin-bottom: 1rem; }}
        .empty-cart p {{ color: var(--text-secondary); }}
        .empty-cart a {{ color: var(--accent-light); text-decoration: underline; }}
        .overlay {{ position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 200; }}
        .spinner-box {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 2rem; text-align: center; }}
        .spinner-box p {{ margin-top: 0.5rem; color: var(--text-secondary); }}
        @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
        .spin {{ display: inline-block; width: 40px; height: 40px; border: 4px solid var(--border); border-top-color: var(--accent); border-radius: 50%; animation: spin 0.8s linear infinite; }}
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
            <div class="total-value">{total_formatted}</div>
            <button class="btn-mp" id="btnPay" onclick="payWithMP()">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="white"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
                Pagar com Mercado Pago
            </button>
            <div class="payment-methods">
                <span>&#128179; PIX</span>
                <span>&#128184; Boleto</span>
                <span>&#128179; Cartão</span>
            </div>
        </div>
        """ if items_html else """
        <div class="empty-cart">
            <div class="icon">&#128722;</div>
            <p>Seu carrinho est&aacute; vazio.</p>
            <p><a href="/">Voltar &agrave; loja</a></p>
        </div>
        ""}
    </div>
    <div class="overlay" id="overlay" style="display:none;">
        <div class="spinner-box">
            <div class="spin"></div>
            <p>Gerando link de pagamento...</p>
        </div>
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
        async function payWithMP() {{
            const btn = document.getElementById('btnPay');
            const overlay = document.getElementById('overlay');
            btn.disabled = true;
            overlay.style.display = 'flex';
            try {{
                // Step 1: Create order from cart
                const r1 = await fetch(`${{SITE}}/api/v1/payments/create-order-from-cart`, {{ method: "POST" }});
                if (!r1.ok) throw new Error('Erro ao criar pedido');
                const orderData = await r1.json();
                const orderId = orderData.order_id;
                // Step 2: Create MP payment preference
                const r2 = await fetch(`${{SITE}}/api/v1/payments/create-preference/${{orderId}}`, {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{}}),
                }});
                if (!r2.ok) throw new Error('Erro ao gerar pagamento');
                const mpData = await r2.json();
                // Step 3: Redirect to Mercado Pago
                const mpUrl = mpData.init_point || mpData.sandbox_init_point;
                if (mpUrl) {{
                    window.location.href = mpUrl;
                }} else {{
                    throw new Error('URL de pagamento não retornada');
                }}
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


# ── Checkout result pages ───────────────────────────────────────────

def _result_page(title: str, icon: str, message: str, color: str, link_text: str, link_url: str) -> HTMLResponse:
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} &#8212; Zap10Shop</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        :root {{
            --bg: #0a0a0f; --surface: #14141f; --card: #1a1a2e;
            --border: #2a2a3e; --text: #f0f0f5; --text-secondary: #a0a0b5;
            --accent: #6c5ce7; --accent-light: #a29bfe;
            --radius: 12px;
        }}
        body {{ font-family: 'Inter', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; display: flex; align-items: center; justify-content: center; }}
        .result-card {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 3rem 2rem; text-align: center; max-width: 480px; }}
        .result-icon {{ font-size: 4rem; margin-bottom: 1rem; }}
        .result-title {{ font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem; }}
        .result-message {{ color: var(--text-secondary); line-height: 1.6; margin-bottom: 2rem; }}
        .result-link {{ display: inline-block; padding: 0.8rem 2rem; background: var(--accent); color: white; border-radius: 999px; text-decoration: none; font-weight: 600; }}
        .result-link:hover {{ background: var(--accent-light); }}
    </style>
</head>
<body>
    <div class="result-card">
        <div class="result-icon">{icon}</div>
        <h1 class="result-title" style="color: {color};">{title}</h1>
        <p class="result-message">{message}</p>
        <a href="{link_url}" class="result-link">{link_text}</a>
    </div>
</body>
</html>"""
    return HTMLResponse(content=html)


@router.get("/checkout/success")
def checkout_success(request: Request, db: Session = Depends(get_db)):
    return _result_page(
        title="Pagamento Aprovado!",
        icon="&#9989;",
        message="Seu pedido foi confirmado e já está sendo processado.<br>Você receberá uma confirmação em breve.",
        color="#00b894",
        link_text="Voltar à Loja",
        link_url=SITE_URL,
    )


@router.get("/checkout/failure")
def checkout_failure(request: Request, db: Session = Depends(get_db)):
    return _result_page(
        title="Pagamento Não Aprovado",
        icon="&#10060;",
        message="Infelizmente o pagamento não foi processado.<br>Tente novamente ou escolha outro método de pagamento.",
        color="#e17055",
        link_text="Tentar Novamente",
        link_url=f"{SITE_URL}/checkout",
    )


@router.get("/checkout/pending")
def checkout_pending(request: Request, db: Session = Depends(get_db)):
    return _result_page(
        title="Pagamento Pendente",
        icon="&#9203;",
        message="Seu pagamento está sendo processado.<br>Assim que confirmado, você receberá uma notificação.",
        color="#fdcb6e",
        link_text="Voltar à Loja",
        link_url=SITE_URL,
    )

'''

content = content[:start_idx] + new_checkout + content[end_idx:]

with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)

print("Done! Checkout page updated with Mercado Pago integration")
