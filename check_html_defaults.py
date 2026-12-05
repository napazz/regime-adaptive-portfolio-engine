with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

keywords = [
    'dash-port-val', 
    'dash-sm-score', 
    'dash-sm-velocity', 
    'dash-sharpe', 
    'dash-mdd', 
    'dash-recom-verdict', 
    'dash-recom-conf', 
    'dash-radar-pct', 
    'kpi-pred-vol', 
    'kpi-pred-crisis-prob',
    'dash-var-val',
    'dash-cvar-val',
    'dash-sortino-val',
    'dash-beta-val'
]

for k in keywords:
    pos = text.find(f'id="{k}"')
    if pos != -1:
        start = max(0, pos - 40)
        end = min(len(text), pos + 80)
        snippet = text[start:end].replace('\n', ' ')
        print(f"{k}: {snippet}")
