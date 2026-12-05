# Script to inject the Interactive Correlation Heatmap Matrix into dashboard/index.html
with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the heatmap rendering logic and regime switching
heatmap_js = '''
    // ==========================================================
    // INTERACTIVE CROSS-ASSET CORRELATION HEATMAP MATRIX
    // ==========================================================
    let currentHeatmapRegime = 'Bull Market';

    function getCorrelationColor(val) {
      // Color ramp: Negative (Green) -> Zero (Neutral/Slate) -> High Positive (Red/Coral)
      if (val >= 0.75) return { bg: 'rgba(239, 68, 68, 0.85)', text: '#FFFFFF' };
      if (val >= 0.50) return { bg: 'rgba(249, 115, 22, 0.75)', text: '#FFFFFF' };
      if (val >= 0.25) return { bg: 'rgba(245, 158, 11, 0.65)', text: '#FFFFFF' };
      if (val >= 0.00) return { bg: 'rgba(51, 65, 85, 0.65)', text: '#E2E8F0' };
      if (val >= -0.25) return { bg: 'rgba(16, 185, 129, 0.55)', text: '#FFFFFF' };
      return { bg: 'rgba(5, 150, 105, 0.80)', text: '#FFFFFF' };
    }

    function renderCorrelationHeatmap(regime) {
      currentHeatmapRegime = regime || currentHeatmapRegime || 'Bull Market';
      const container = document.getElementById('interactive-heatmap-container');
      if (!container) return;

      const baseData = currentDashboardData?.risk_analytics?.correlation_matrix;
      const assets = baseData?.assets || ['BTC', 'ETH', 'SOL', 'SPY', 'GLD', 'SLV', 'USO', 'UNG', 'CPER'];
      const rawMatrix = baseData?.matrix || [];

      // Generate regime-adjusted correlation matrix:
      // - Crisis: Correlations surge towards +0.85 to +0.95 (systemic contagion), except Gold decoupling
      // - Bear: Moderate correlation elevation across equities & crypto
      // - Bull: Natural baseline diversification
      const n = assets.length;
      const matrix = [];

      for (let i = 0; i < n; i++) {
        matrix[i] = [];
        for (let j = 0; j < n; j++) {
          if (i === j) {
            matrix[i][j] = 1.0;
            continue;
          }
          let baseVal = (rawMatrix[i] && rawMatrix[i][j] !== undefined) ? rawMatrix[i][j] : 0.35;
          let val = baseVal;
          const a1 = assets[i];
          const a2 = assets[j];
          const isGold = (a1 === 'GLD' || a2 === 'GLD');

          if (currentHeatmapRegime === 'Crisis') {
            if (isGold) {
              val = baseVal * 0.2 - 0.25; // Gold decouples negatively
            } else {
              val = Math.min(0.96, Math.max(0.65, baseVal * 1.6 + 0.30)); // Severe contagion spike
            }
          } else if (currentHeatmapRegime === 'Bear Market') {
            if (isGold) {
              val = baseVal * 0.5;
            } else {
              val = Math.min(0.85, baseVal * 1.25 + 0.10);
            }
          } else {
            val = baseVal; // Bull baseline
          }
          matrix[i][j] = Math.max(-1.0, Math.min(1.0, val));
        }
      }

      // Build Interactive Table
      let tableHtml = `
        <table class="data-table" style="width:100%; text-align:center; font-size:0.74rem; font-family:var(--font-mono); border-collapse:separate; border-spacing:3px;">
          <thead>
            <tr>
              <th style="background:transparent; border:none; padding:4px 6px;"></th>
      `;

      assets.forEach(a => {
        tableHtml += `<th style="padding:6px 4px; font-weight:700; color:#F8FAFC; background:var(--card-inner); border-radius:4px;">${a}</th>`;
      });
      tableHtml += `</tr></thead><tbody>`;

      for (let i = 0; i < n; i++) {
        tableHtml += `<tr><td style="font-weight:700; padding:6px 8px; color:#F8FAFC; background:var(--card-inner); border-radius:4px; text-align:left;">${assets[i]}</td>`;
        for (let j = 0; j < n; j++) {
          const val = matrix[i][j];
          const colorObj = getCorrelationColor(val);
          const valStr = (val >= 0 ? '+' : '') + val.toFixed(2);
          const isDiag = (i === j);
          const title = `${assets[i]} vs ${assets[j]}: ${valStr} (${currentHeatmapRegime})`;
          tableHtml += `
            <td title="${title}" style="background:${isDiag ? 'var(--card-inner)' : colorObj.bg}; color:${isDiag ? '#94A3B8' : colorObj.text}; font-weight:${isDiag ? '600' : '700'}; padding:6px 3px; border-radius:4px; cursor:default; transition:transform 0.15s ease;" onmouseenter="this.style.transform='scale(1.12)'" onmouseleave="this.style.transform='scale(1.0)'">
              ${valStr}
            </td>
          `;
        }
        tableHtml += `</tr>`;
      }

      tableHtml += `</tbody></table>`;

      // Legend indicator
      tableHtml += `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:0.6rem; font-size:0.7rem; color:var(--text-muted); font-family:var(--font-mono);">
          <div style="display:flex; gap:0.6rem; align-items:center;">
            <span>Negative Hedging:</span>
            <span style="display:inline-block; width:12px; height:12px; background:rgba(5, 150, 105, 0.85); border-radius:2px;"></span>
            <span style="display:inline-block; width:12px; height:12px; background:rgba(51, 65, 85, 0.65); border-radius:2px;"></span>
            <span style="display:inline-block; width:12px; height:12px; background:rgba(239, 68, 68, 0.85); border-radius:2px;"></span>
            <span>High Contagion</span>
          </div>
          <div>Active Matrix Regime: <strong style="color:var(--text-main);">${currentHeatmapRegime}</strong></div>
        </div>
      `;

      container.innerHTML = tableHtml;
    }

    function switchHeatmapRegime(regime) {
      ['bull', 'bear', 'crisis'].forEach(r => {
        const btn = document.getElementById('btn-hm-' + r);
        if (btn) btn.classList.remove('active');
      });
      if (regime === 'Bull Market') document.getElementById('btn-hm-bull')?.classList.add('active');
      else if (regime === 'Bear Market') document.getElementById('btn-hm-bear')?.classList.add('active');
      else if (regime === 'Crisis') document.getElementById('btn-hm-crisis')?.classList.add('active');

      renderCorrelationHeatmap(regime);
    }
    window.switchHeatmapRegime = switchHeatmapRegime;
    window.renderCorrelationHeatmap = renderCorrelationHeatmap;
'''

# Insert this function into index.html right before `function switchTab`
target = "function switchTab(pageId) {"
if target in content:
    content = content.replace(target, heatmap_js + "\n    " + target, 1)
    print("Injected renderCorrelationHeatmap and switchHeatmapRegime functions.")
else:
    print("Warning: target function switchTab not found.")

# Also trigger renderCorrelationHeatmap inside loadDashboardData and when switching to 'risk' tab
hook_tab = "else if (pageId === 'risk') {"
hook_tab_replacement = """else if (pageId === 'risk') {
          renderCorrelationHeatmap();"""
if hook_tab in content:
    content = content.replace(hook_tab, hook_tab_replacement, 1)
    print("Added renderCorrelationHeatmap call to switchTab('risk').")

# Add renderCorrelationHeatmap call to loadDashboardData
hook_load = "renderAllocationControl();"
hook_load_replacement = """renderAllocationControl();
      renderCorrelationHeatmap();"""
if hook_load in content:
    content = content.replace(hook_load, hook_load_replacement, 1)
    print("Added renderCorrelationHeatmap call to loadDashboardData.")

with open('dashboard/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Correlation Heatmap implementation completed successfully!")
