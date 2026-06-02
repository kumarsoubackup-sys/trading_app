async function refreshBook() {
  const r = await fetch('/api/paper/book').then(r=>r.json());
  const b = r.book;
  let html = `<p><b>Cash:</b> ₹${b.cash.toFixed(2)}</p><h4>Positions</h4><ul>`;
  for (const [k,v] of Object.entries(b.positions))
    if (v.qty) html += `<li>${k}: ${v.qty} @ avg ${v.avg.toFixed(2)}</li>`;
  html += '</ul><h4>Trades</h4><ul>';
  b.trades.slice(-10).reverse().forEach(t =>
    html += `<li>${t.time} ${t.side} ${t.qty} ${t.ticker} @ ${t.price}</li>`);
  document.getElementById('paperBook').innerHTML = html + '</ul>';
}

async function trade(side) {
  const r = await fetch('/api/paper/trade', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({
      ticker: document.getElementById('ticker').value,
      side,
      qty: document.getElementById('pQty').value,
      price: document.getElementById('pPrice').value
    })
  }).then(r=>r.json());
  if (!r.ok) alert(r.msg);
  refreshBook();
}

document.getElementById('pBuy').onclick = () => trade('BUY');
document.getElementById('pSell').onclick = () => trade('SELL');
document.getElementById('pReset').onclick = async () => {
  await fetch('/api/paper/reset', {method:'POST'});
  refreshBook();
};
refreshBook();