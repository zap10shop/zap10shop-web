"""Fix checkout_page by replacing nested f-string with pre-computed variables."""
import ast

with open('zap10shop/api/routers/seo.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Lines to remove: 1158-1179 (0-indexed: 1157-1178)
# Replace with simple variable references

new_lines = lines[:1157]  # Before line 1158
new_lines.append('        {items_section_html}\n')
new_lines.append('        {checkout_block}\n')
new_lines.extend(lines[1179:])  # From line 1180 onwards

with open('zap10shop/api/routers/seo.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"Removed lines 1158-1179, inserted variable references")
print(f"Original: {len(lines)} lines, New: {len(new_lines)} lines")

# Verify syntax
try:
    content = open('zap10shop/api/routers/seo.py', encoding='utf-8').read()
    ast.parse(content)
    print("✅ Syntax is valid!")
except SyntaxError as e:
    print(f"❌ Syntax error: {e}")
