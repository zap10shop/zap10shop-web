"""Fix the checkout_page function by removing nested f-strings."""
import ast

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the problematic nested f-string pattern with pre-computed sections
# The issue: {f"""..."""} inside f"""...""" is invalid Python

# Find the section to replace
# Pattern: from count_word definition to the end of the checkout_page function

# Locate the start of checkout_page
checkout_start = content.find('def checkout_page(')
result_start = content.find('def _result_page(')

if checkout_start < 0 or result_start < 0:
    print(f"Cannot find function markers: checkout_start={checkout_start}, result_start={result_start}")
    exit(1)

# Extract the full checkout_page function
full_checkout = content[checkout_start:result_start]

# Find the items_html building section (before the main html = f""")
# Replace the nested f-string with pre-computed variables

old_checkout = full_checkout

# Build new version with pre-computed sections
new_checkout = '''def checkout_page(request: Request):
    """Checkout page with Mercado Pago integration."""
    # Get or create cart_id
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
                                <button class="btn-remove" onclick="removeItem({product.id})">&#10005;</button>
                            </div>
                        </div>
                    </div>
                    """
        finally:
            db.close()
    
    count_word = "itens" if count != 1 else "item"
    total_formatted = f"R$ {total:,.2f}"
    
    # Pre-compute the conditional sections to avoid nested f-strings
    items_section = f'<div class="checkout-items">{items_html}</div>' if items_html else ''
    
    if items_html:
        checkout_section = f'''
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
        '''
    else:
        checkout_section = '''
        <div class="empty-cart">
            <div class="icon">&#128722;</div>
            <p>Seu carrinho está vazio.</p>
            <p><a href="/">Voltar à loja</a></p>
        </div>
        '''
    
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Checkout - Zap10Shop</title>
    <meta name="description" content="Finalize sua compra com segurança via Mercado Pago. PIX, Boleto ou Cartão." />
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: #0a0a1a; color: #e2e8f0; font-family: system-ui, sans-serif; min-height: 100vh; }}
        .checkout-header {{ background: #0f0f2a; border-bottom: 1px solid rgba(99,102,241,0.2); padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; }}
        .logo {{ font-size: 1.5rem; font-weight: 800; background: linear-gradient(135deg, #8b5cf6, #06b6d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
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
        .btn-remove {{ background: transparent; border: none; color: #f87171; cursor: pointer; font-size: 1.2rem; margin-left: 1rem; }}
        .checkout-total {{ background: #14142a; border: 1px solid rgba(99,102,241,0.3); border-radius: 16px; padding: 1.5rem; text-align: center; }}
        .total-label {{ font-size: 1.1rem; color: #94a3b8; margin-bottom: 0.5rem; }}
        .total-value {{ font-size: 2rem; font-weight: 800; color: #34d399; margin-bottom: 1.5rem; }}
        .btn-mp {{ background: #009ee3; color: white; border: none; padding: 1rem 2rem; border-radius: 12px; font-size: 1.1rem; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 0.5rem; transition: all 0.2s; }}
        .btn-mp:hover {{ background: #007bb5; transform: translateY(-2px); }}
        .payment-methods {{ margin-top: 1rem; display: flex; gap: 1rem; justify-content: center; color: #94a3b8; font-size: 0.9rem; }}
        .empty-cart {{ text-align: center; padding: 3rem; background: #14142a; border-radius: 16px; }}
        .empty-cart .icon {{ font-size: 4rem; margin-bottom: 1rem; }}
        .empty-cart a {{ color: #8b5cf6; text-decoration: none; }}
        .toast {{ position: fixed; bottom: 2rem; left: 50%; transform: translateX(-50%); background: #1e293b; color: #e2e8f0; padding: 1rem 2rem; border-radius: 12px; border: 1px solid rgba(99,102,241,0.3); opacity: 0; transition: opacity 0.3s; z-index: 1000; }}
        .toast.show {{ opacity: 1; }}
    </style>
</head>
<body>
    <header class="checkout-header">
        <div class="logo">&#9889; Zap10Shop</div>
        <a href="/" style="color: #a5b4fc; text-decoration: none;">&larr; Voltar à loja</a>
    </header>
    <main class="checkout-container">
        <h1 class="checkout-title">Seu Carrinho ({count} {count_word})</h1>
        {items_section}
        {checkout_section}
    </main>
    <div class="toast" id="toast"></div>
    <script>
        function showToast(msg) {{
            const t = document.getElementById('toast');
            t.textContent = msg;
            t.classList.add('show');
            setTimeout(() => t.classList.remove('show'), 2500);
        }}
        function changeQty(id, qty) {{
            if (qty < 1) {{ removeItem(id); return; }}
            fetch('/api/v1/cart/' + id, {{ method: 'PUT', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ quantity: qty }}) }})
                .then(r => r.json()).then(() => location.reload())
                .catch(() => showToast('Erro ao atualizar'));
        }}
        function removeItem(id) {{
            fetch('/api/v1/cart/' + id, {{ method: 'DELETE' }})
                .then(r => r.json()).then(() => location.reload())
                .catch(() => showToast('Erro ao remover'));
        }}
        function payWithMP() {{
            const btn = document.getElementById('btnPay');
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span> Processando...';
            fetch('/api/v1/payments/create', {{ method: 'POST' }})
                .then(r => r.json())
                .then(data => {{
                    if (data.init_point) {{ window.location.href = data.init_point; }}
                    else {{ showToast('Erro: ' + (data.detail || 'Não foi possível criar o pagamento')); btn.disabled = false; btn.innerHTML = 'Pagar com Mercado Pago'; }}
                }})
                .catch(() => {{ showToast('Erro de conexão'); btn.disabled = false; btn.innerHTML = 'Pagar com Mercado Pago'; }});
        }}
    </script>
</body>
</html>"""
    
    return HTMLResponse(content=html)

'''

# Replace in the main content
new_content = content[:checkout_start] + new_checkout + content[result_start:]

with open('zap10shop/api/routers/seo.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Fixed checkout_page function")
print("Verifying syntax...")

# Verify
try:
    ast.parse(open('zap10shop/api/routers/seo.py', encoding='utf-8').read())
    print("✅ Syntax is valid!")
except SyntaxError as e:
    print(f"❌ Syntax error: {e}")
