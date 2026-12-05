import re

with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

s_matches = list(re.finditer(r'<script\b[^>]*>([\s\S]*?)</script>', text))
js_code = s_matches[-1].group(1)

# Check all button onclicks and input oninputs
onclicks = re.findall(r'onclick="([^"]+)"', text)
oninputs = re.findall(r'oninput="([^"]+)"', text)
onchanges = re.findall(r'onchange="([^"]+)"', text)

print(f"Total onclick handlers: {len(onclicks)}")
print(f"Total oninput handlers: {len(oninputs)}")
print(f"Total onchange handlers: {len(onchanges)}")

# Check if referenced functions exist in js_code
all_handlers = onclicks + oninputs + onchanges
missing_funcs = set()

for h in all_handlers:
    # extract function name before (
    m = re.match(r'([a-zA-Z0-9_]+)\(', h.strip())
    if m:
        func_name = m.group(1)
        if func_name in ['alert', 'confirm', 'parseInt', 'parseFloat', 'open', 'close']:
            continue
        # Check if function exists in js_code or window
        pattern = rf'function\s+{func_name}\b|window\.{func_name}\s*='
        if not re.search(pattern, js_code):
            missing_funcs.add(func_name)

print("Missing or undefined functions in handlers:", missing_funcs)

# Check canvas IDs referenced in getOrCreateChart vs HTML canvas elements
chart_canvas_calls = re.findall(r'getOrCreateChart\([\'"]([^\'"]+)[\'"]', js_code)
html_canvases = set(re.findall(r'<canvas\s+[^>]*id=[\'"]([^\'"]+)[\'"]', text))

print("Canvases instantiated via getOrCreateChart:", len(chart_canvas_calls))
for c in chart_canvas_calls:
    if c not in html_canvases:
        print(f"  WARNING: Canvas '{c}' instantiated in JS but NOT found in HTML!")
    else:
        print(f"  OK: Canvas '{c}' found in HTML.")

# Check all element IDs accessed via document.getElementById
dom_gets = set(re.findall(r'document\.getElementById\([\'"]([^\'"]+)[\'"]\)', js_code))
html_ids = set(re.findall(r'\bid=[\'"]([^\'"]+)[\'"]', text))

missing_ids = []
for gid in dom_gets:
    if gid not in html_ids:
        missing_ids.append(gid)

print(f"Total getElementById queries: {len(dom_gets)}")
print(f"Missing DOM IDs queried in JS ({len(missing_ids)}):", missing_ids)
