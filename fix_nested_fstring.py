"""Fix the nested f-string problem in checkout_page."""

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The problem: at line ~1130 (relative line 104 in checkout_page)
# There's a nested f-string: {f"""..."""} inside the main f-string
# This confuses Python's parser.

# Replace the ternary with a simpler approach

# Find the problematic section - the items_html ternary
old_section = '''{"<div class=\\"checkout-items\\">" + items_html + "</div>" if items_html else ""}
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
        ""}'''

# Replace with a pre-computed variable approach
# First, let's change the structure: compute items_section and checkout_section before the main template

# Find the line before the main html = f"""
old_pre = '''    count_word = "itens" if count != 1 else "item"
    total_formatted = f"R$ {total:,.2f}"'''

# Actually the issue is different - let me check the exact pattern
print("Searching for exact pattern...")

# Look for the nested f-string
idx = content.find('{f"""')
if idx >= 0:
    print(f"Found nested f-string at position {idx}")
    # Show context
    start = max(0, idx - 200)
    end = min(len(content), idx + 500)
    print("Context:")
    print(content[start:end])
else:
    print("No nested f-string found")
