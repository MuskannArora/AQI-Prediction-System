import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('model.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = [c for c in nb['cells'] if c['cell_type'] == 'code']

# Print cells 11 onwards
for i in range(10, len(cells)):
    source = ''.join(cells[i]['source'])
    print(f"--- Cell {i+1} ---")
    print(source)
    print()
