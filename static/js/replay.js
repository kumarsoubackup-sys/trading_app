let replayTimer = null, speed = 1;

async function rLoad() {
  const t = document.getElementById('ticker').value;
  const tf = document.getElementById('timeframe').value;
  await fetch('/api/replay/load', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ticker:t, timeframe:tf})
  });
}

async function rTick() {
  const r = await fetch('/api/replay/frame').then(r=>r.json());
  if (!r.ok) return;
  const fig = JSON.parse(r.fig);
  Plotly.react('replayChart', fig.data, fig.layout, {responsive:true});
}

document.getElementById('rPlay').onclick = async () => {
  await rLoad();
  await fetch('/api/replay/play', {method:'POST'});
  if (replayTimer) clearInterval(replayTimer);
  replayTimer = setInterval(rTick, 1000 / speed);
};
document.getElementById('rStop').onclick = async () => {
  await fetch('/api/replay/stop', {method:'POST'});
  if (replayTimer) clearInterval(replayTimer);
};
document.getElementById('rReset').onclick = async () => {
  await fetch('/api/replay/reset', {method:'POST'});
  if (replayTimer) clearInterval(replayTimer);
  document.getElementById('replayChart').innerHTML = '';
};
document.getElementById('rSpeed').oninput = async (e) => {
  speed = parseFloat(e.target.value);
  document.getElementById('rSpeedVal').textContent = speed + 'x';
  await fetch('/api/replay/speed', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({speed})
  });
  if (replayTimer) {
    clearInterval(replayTimer);
    replayTimer = setInterval(rTick, 1000 / speed);
  }
};