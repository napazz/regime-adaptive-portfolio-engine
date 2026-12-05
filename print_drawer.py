with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="asset-drawer"' in l:
        for j in range(i-2, min(len(lines), i+60)):
            print(f'{j+1}: {lines[j]}', end='')
        break
