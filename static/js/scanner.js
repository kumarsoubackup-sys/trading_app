let scanTimer = null;

async function runScan() {
  const tf = document.getElementById('scanTf').value;
  const r = await fetch(`/api/scan?timeframe=${tf}`).then(r=>r.json());
  const tb = document.querySelector('#scanTable tbody');
  tb.innerHTML = '';
  r.rows
    .filter(x => x.decision.includes('STRONG'))
    .sort((a,b)=>b.confidence-a.confidence)
    .forEach(x => {
      const tr = document.createElement('tr');
      tr.className = x.decision.includes('BUY') ? 'buy-row' : 'sell-row';
      tr.innerHTML = `<td>${x.time}</td><td>${x.ticker}</td>
        <td>${x.close.toFixed(2)}</td><td>${x.decision}</td>
        <td>${x.confidence.toFixed(1)}%</td><td>${x.hmm}</td>
        <td>${x.triple_buy_n}</td><td>${x.triple_sell_n}</td>`;
      tb.appendChild(tr);
    });
}

function setupAuto() {
  if (scanTimer) clearInterval(scanTimer);
  if (document.getElementById('scanAuto').checked)
    scanTimer = setInterval(runScan, 60000);
}

document.getElementById('scanRun').onclick = runScan;
document.getElementById('scanReset').onclick = async () => {
  await fetch('/api/scan/reset', {method:'POST'});
  runScan();
};
document.getElementById('scanAuto').onchange = setupAuto;
runScan(); setupAuto();