"""Fix the checkout_page - replace nested f-string with pre-computed variables."""
import ast

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the section to replace - from count_word to html = f"""
# Replace with pre-computed checkout_section variable

old_section = '''    count_word = "itens" if count != 1 else "item"
    total_formatted = f"R$ {total:,.2f}"

    html = f"""<!DOCTYPE html>'''

new_section = '''    count_word = "itens" if count != 1 else "item"
    total_formatted = f"R$ {total:,.2f}"

    # Pre-compute conditional sections to avoid nested f-strings
    if items_html:
        items_section = '<div class="checkout-items">' + items_html + '</div>'
        checkout_section = """
        <div class="checkout-total">
            <div class="total-label">Total</div>
            <div class="total-value">""" + total_formatted + """</div>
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
        """
    else:
        items_section = ''
        checkout_section = """
        <div class="empty-cart">
            <div class="icon">&#128722;</div>
            <p>Seu carrinho está vazio.</p>
            <p><a href="/">Voltar à loja</a></p>
        </div>
        """

    html = f"""<!DOCTYPE html>'''

if old_section not in content:
    print("Could not find old section!")
    # Show what's around count_word
    idx = content.find('count_word = "itens"')
    if idx >= 0:
        print(f"Found count_word at {idx}")
        print(content[idx:idx+200])
    exit(1)

content = content.replace(old_section, new_section)

# Now also need to fix the template body - replace the nested f-string references
# In the HTML, replace:
# {"<div class=\"checkout-items\">"...}  with  {items_section}
# {f"""...""" if items_html else """..."""} with {checkout_section}

# Find and replace in the HTML template
old_items = '''{"<div class=\\"checkout-items\\">" + items_html + "</div>" if items_html else ""}
        {f"""'''

# This won't work because it's inside f-string - need to find the actual lines in the template
# Let me find where the template body references these

# Find the checkout-container section in the HTML
html_idx = content.find('html = f"""<!DOCTYPE html>')
if html_idx < 0:
    print("Could not find html = f-string")
    exit(1)

# Find the line with checkout-container
container_idx = content.find('checkout-container', html_idx)
print(f"Found checkout-container at {container_idx}")

# Show the context
start = max(0, container_idx - 500)
end = min(len(content), container_idx + 2000)
print("=== CONTEXT ===")
print(content[start:end])
print("=== END CONTEXT ===")

