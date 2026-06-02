let refreshTimer = null;

async function loadChart() {
  const t = document.getElementById('ticker').value;
  const tf = document.getElementById('timeframe').value;
  const r = await fetch(`/api/chart?ticker=${t}&timeframe=${tf}`).then(r=>r.json());
  if (!r.ok) return alert(r.msg);
  const fig = JSON.parse(r.fig);
  Plotly.react('chart', fig.data, fig.layout, {responsive:true});
  document.getElementById('pPrice').value = r.last_price.toFixed(2);
}

function setupAutoRefresh() {
  if (refreshTimer) clearInterval(refreshTimer);
  if (document.getElementById('autoRefresh').checked) {
    refreshTimer = setInterval(loadChart, 60000);
  }
}

document.getElementById('loadBtn').onclick = loadChart;
document.getElementById('autoRefresh').onchange = setupAutoRefresh;

// Tab switching
document.querySelectorAll('.tab').forEach(b => b.onclick = () => {
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  document.querySelectorAll('.panel').forEach(x=>x.classList.remove('active'));
  b.classList.add('active');
  document.getElementById('tab-'+b.dataset.tab).classList.add('active');
});

loadChart(); setupAutoRefresh();