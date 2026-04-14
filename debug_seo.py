"""Debug: find unclosed f-string in checkout_page function."""

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the checkout_page function
start = content.find('def checkout_page(')
end = content.find('def _result_page(')

if start < 0 or end < 0:
    print(f"Could not find markers: start={start}, end={end}")
    exit(1)

section = content[start:end]
lines = section.split('\n')

# Find f-string boundaries
in_fstring = False
for i, line in enumerate(lines):
    # Skip docstrings
    stripped = line.strip()
    if stripped.startswith('"""') and i > 0 and i < 3:
        continue
    
    # Check for f-string starts
    if 'f"""' in line:
        if in_fstring:
            print(f"Line {i}: ** NESTED f-string: {line[:80]}")
        else:
            print(f"Line {i}: F-STRING START: {line[:80]}")
            in_fstring = True
    
    # Check for f-string ends (""" without f""")
    if '"""' in line and 'f"""' not in line:
        if in_fstring:
            print(f"Line {i}: F-STRING END: {line[:80]}")
            in_fstring = False

print(f"\nFinal state: in_fstring={in_fstring}")
if in_fstring:
    print("PROBLEM: f-string is never closed!")
