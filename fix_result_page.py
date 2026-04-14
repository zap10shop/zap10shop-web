"""Fix _result_page function in seo.py - avoid f-string with CSS braces."""

filepath = 'zap10shop/api/routers/seo.py'

with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Find markers
start_marker = 'def _result_page(title: str, icon: str, message: str, color: str, link_text: str, link_url: str) -> HTMLResponse:'
end_marker = '@router.get("/checkout/success")'

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx < 0 or end_idx < 0:
    print(f"ERROR: start={start_idx}, end={end_idx}")
    exit(1)

# New function using .format() instead of f-string
new_func = '''def _result_page(title, icon, message, color, link_text, link_url):
    tmpl = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} &#8212; Zap10Shop</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        :root {
            --bg: #0a0a0f; --surface: #14141f; --card: #1a1a2e;
            --border: #2a2a3e; --text: #f0f0f5; --text-secondary: #a0a0b5;
            --accent: #6c5ce7; --accent-light: #a29bfe;
            --radius: 12px;
        }
        body { font-family: 'Inter', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
        .result-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 3rem 2rem; text-align: center; max-width: 480px; }
        .result-icon { font-size: 4rem; margin-bottom: 1rem; }
        .result-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem; }
        .result-message { color: var(--text-secondary); line-height: 1.6; margin-bottom: 2rem; }
        .result-link { display: inline-block; padding: 0.8rem 2rem; background: var(--accent); color: white; border-radius: 999px; text-decoration: none; font-weight: 600; }
        .result-link:hover { background: var(--accent-light); }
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
    html = tmpl.format(
        title=title,
        icon=icon,
        message=message,
        color=color,
        link_url=link_url,
        link_text=link_text,
    )
    return HTMLResponse(content=html)


'''

content = content[:start_idx] + new_func + content[end_idx:]

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! Fixed _result_page function")
