# Fix closeAssetDrawer and openAssetDrawer in index.html
with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

drawer_funcs = '''
    // ==========================================================
    // ASSET DETAIL DRAWER CONTROLLER
    // ==========================================================
    function openAssetDrawer(assetSymbol) {
      const drawer = document.getElementById('asset-drawer');
      const backdrop = document.getElementById('drawer-backdrop');
      if (!drawer || !backdrop) return;

      const sym = assetSymbol || 'BTC';
      const nameEl = document.getElementById('drawer-asset-name');
      const symEl = document.getElementById('drawer-asset-symbol');
      const classEl = document.getElementById('drawer-asset-class');
      const targetWEl = document.getElementById('drawer-target-weight');
      const curWEl = document.getElementById('drawer-current-weight');
      const barEl = document.getElementById('drawer-weight-bar');
      const driftEl = document.getElementById('drawer-drift-val');
      const verdictEl = document.getElementById('drawer-rebalance-verdict');

      if (symEl) symEl.innerText = sym;
      if (nameEl) nameEl.innerText = (typeof ASSET_NAMES !== 'undefined' && ASSET_NAMES[sym]) ? ASSET_NAMES[sym] : `${sym} / USD Proxy`;
      
      const isCrypto = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP', 'ADA', 'DOGE', 'AVAX', 'DOT', 'LINK'].includes(sym);
      const isEquity = ['SPY', 'QQQ', 'NVDA', 'AAPL', 'MSFT', 'AMZN', 'GOOGL', 'META', 'TSLA'].includes(sym);
      if (classEl) {
        classEl.innerText = isCrypto ? 'Crypto Asset' : (isEquity ? 'US Equity' : 'Commodity / Safe');
        classEl.className = isCrypto ? 'badge badge-bull' : 'badge';
      }

      const targetW = (typeof DEFAULT_WEIGHTS !== 'undefined' && DEFAULT_WEIGHTS[sym] !== undefined) ? DEFAULT_WEIGHTS[sym] : 0.05;
      const curW = (typeof currentCustomWeights !== 'undefined' && currentCustomWeights[sym] !== undefined) ? currentCustomWeights[sym] : targetW;
      const drift = (curW - targetW) * 100;

      if (targetWEl) targetWEl.innerText = (targetW * 100).toFixed(1) + '%';
      if (curWEl) curWEl.innerText = (curW * 100).toFixed(1) + '%';
      if (barEl) barEl.style.width = Math.min(100, Math.max(5, curW * 100 * 2.5)) + '%';
      if (driftEl) {
        driftEl.innerText = (drift >= 0 ? '+' : '') + drift.toFixed(1) + '%';
        driftEl.style.color = Math.abs(drift) > 3.0 ? 'var(--coral)' : 'var(--moss-green)';
      }
      if (verdictEl) {
        verdictEl.innerText = Math.abs(drift) > 3.0 ? 'Rebalance Drift Warning' : 'Within Safe Range';
      }

      // Check Alpaca live position
      const alpPositions = currentDashboardData?.allocation?.alpaca_positions || [];
      const pos = alpPositions.find(p => (p.symbol === sym || p.alpaca_symbol === sym));
      const qtyEl = document.getElementById('drawer-alpaca-qty');
      const valEl = document.getElementById('drawer-alpaca-val');
      const entryEl = document.getElementById('drawer-alpaca-entry');
      const pnlEl = document.getElementById('drawer-alpaca-pnl');

      if (pos) {
        if (qtyEl) qtyEl.innerText = Number(pos.qty).toFixed(4);
        if (valEl) valEl.innerText = '$' + Number(pos.market_value).toLocaleString(undefined, {minimumFractionDigits: 2});
        if (entryEl) entryEl.innerText = '$' + Number(pos.avg_entry_price || pos.current_price).toLocaleString(undefined, {minimumFractionDigits: 2});
        if (pnlEl) {
          const pnl = Number(pos.unrealized_pl || 0);
          pnlEl.innerText = (pnl >= 0 ? '+$' : '-$') + Math.abs(pnl).toFixed(2);
          pnlEl.style.color = pnl >= 0 ? 'var(--moss-green)' : 'var(--coral)';
        }
      } else {
        if (qtyEl) qtyEl.innerText = '0.0000';
        if (valEl) valEl.innerText = '$0.00';
        if (entryEl) entryEl.innerText = '$0.00';
        if (pnlEl) pnlEl.innerText = '$0.00 (0.0%)';
      }

      drawer.classList.add('open');
      backdrop.style.display = 'block';
    }

    function closeAssetDrawer() {
      const drawer = document.getElementById('asset-drawer');
      const backdrop = document.getElementById('drawer-backdrop');
      if (drawer) drawer.classList.remove('open');
      if (backdrop) backdrop.style.display = 'none';
    }
    window.openAssetDrawer = openAssetDrawer;
    window.closeAssetDrawer = closeAssetDrawer;
'''

# Insert right before window.addEventListener('DOMContentLoaded', loadDashboardData);
target = "window.addEventListener('DOMContentLoaded', loadDashboardData);"
if target in content:
    content = content.replace(target, drawer_funcs + "\n    " + target, 1)
    print("Injected openAssetDrawer and closeAssetDrawer successfully.")
else:
    print("Warning: target not found.")

with open('dashboard/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
