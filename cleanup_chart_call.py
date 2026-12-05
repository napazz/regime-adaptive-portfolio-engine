with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the obsolete getOrCreateChart('chart-correlation-heatmap'...) proxy block with renderCorrelationHeatmap()
old_proxy_block = """      // Correlation Heatmap (use bar chart as a proxy - Chart.js doesn't have native heatmap)
      if (data.risk_analytics && data.risk_analytics.correlation_matrix) {
        const cm = data.risk_analytics.correlation_matrix;
        const assets = cm.assets || [];
        const matrix = cm.matrix || [];
        // Create a grouped bar showing each asset's avg correlation
        const avgCorr = assets.map((_, i) => {
          const row = matrix[i] || [];
          const others = row.filter((_, j) => j !== i);
          return others.length > 0 ? others.reduce((a, b) => a + b, 0) / others.length : 0;
        });
        getOrCreateChart('chart-correlation-heatmap', {
          type: 'bar',
          data: {
            labels: assets,
            datasets: [{
              label: 'Avg Cross-Correlation',
              data: avgCorr.map(v => parseFloat(v.toFixed(3))),
              backgroundColor: avgCorr.map(v => v > 0.5 ? '#DC2626' : v > 0.2 ? '#D9714E' : '#3D6B5C')
            }]
          },
          options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: -0.5, max: 1.0 } } }
        });
      }"""

new_proxy_block = """      // Render Interactive Cross-Asset Correlation Heatmap Matrix (9x9 Dynamic Grid)
      if (typeof renderCorrelationHeatmap === 'function') {
        renderCorrelationHeatmap();
      }"""

if old_proxy_block in content:
    content = content.replace(old_proxy_block, new_proxy_block)
    print("Cleaned up obsolete proxy chart call and replaced with renderCorrelationHeatmap.")
else:
    print("Warning: old_proxy_block not found.")

with open('dashboard/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
