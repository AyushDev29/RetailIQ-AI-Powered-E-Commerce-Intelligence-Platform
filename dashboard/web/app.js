const icons = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  chart: '<path d="M3 20h18M5 16l5-6 4 3 6-9"/><path d="M16 4h4v4"/>',
  box: '<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 5v9l9 5 9-5V8M12 13v9"/>',
  spark: '<path d="m12 2 2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4L12 2Z"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5M3 16l9 5 9-5"/>',
  refresh: '<path d="M20 8a8 8 0 0 0-14-2L4 9m0-5v5h5M4 16a8 8 0 0 0 14 2l2-3m0 5v-5h-5"/>',
  pin: '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
  wallet: '<rect x="3" y="5" width="18" height="15" rx="3"/><path d="M3 9h18m-5 5h3"/>',
  receipt: '<path d="M5 3l3 2 4-2 4 2 3-2v18l-3-2-4 2-4-2-3 2V3Zm4 7h6m-6 4h6"/>',
  people: '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m1-15a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5v1"/>',
  return: '<path d="M9 5 4 10l5 5M4 10h10a6 6 0 0 1 0 12"/>',
  alert: '<path d="m12 3 10 18H2L12 3Zm0 6v5m0 3v1"/>',
  search: '<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/>',
};
const icon = name => '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">' + (icons[name] || '') + '</svg>';
document.querySelectorAll('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });
const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num = value => new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }).format(Number(value) || 0);
const money = value => '₹' + num(value);
const compact = value => {
  const n = Number(value) || 0;
  if (Math.abs(n) >= 10000000) return '₹' + (n / 10000000).toFixed(1) + 'Cr';
  if (Math.abs(n) >= 100000) return '₹' + (n / 100000).toFixed(1) + 'L';
  if (Math.abs(n) >= 1000) return '₹' + (n / 1000).toFixed(1) + 'k';
  return money(n);
};
const colors = ['#16856e','#e0a54e','#70a8c5','#aa85be','#da8065','#7ca972','#6c91a7','#b2a36f'];
const state = { view: 'overview', data: null, zone: '', request: 0 };
const views = {
  overview: ['Overview', 'Store overview', 'A clear view of your store’s performance.'],
  sales: ['Sales analytics', 'Sales analytics', 'Explore revenue, receipts and product performance.'],
  inventory: ['Inventory', 'Inventory', 'Monitor the latest recorded stock across your products.'],
  company: ['Company agents', 'Company operations', 'Follow department decisions and their effects across branches.'],
  ai: ['AI insights', 'AI insights', 'Forecasts and model insights will appear here after training.'],
};

function floorPlan(departments) {
  const zones = departments.slice(0, 6);
  const project = (x, y, z = 0) => [250 + (x - y) * 13, 58 + (x + y) * 6 - z * 11];
  const points = coords => coords.map(c => project(...c).join(',')).join(' ');
  const poly = (coords, fill, stroke, extra = '') => '<polygon points="' + points(coords) + '" fill="' + fill + '" stroke="' + stroke + '" stroke-width=".7" ' + extra + '/>';
  const rect = (x, y, w, d, z = 0) => [[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z]];
  function box(x, y, w, d, z, h, top, front, side) {
    return poly([[x,y+d,z],[x+w,y+d,z],[x+w,y+d,z+h],[x,y+d,z+h]], front, '#31594d') +
      poly([[x+w,y,z],[x+w,y+d,z],[x+w,y+d,z+h],[x+w,y,z+h]], side, '#31594d') +
      poly(rect(x,y,w,d,z+h), top, '#456d5d');
  }
  let art = '<svg viewBox="0 0 520 260" role="group" aria-label="Illustrative interactive store floor plan">' +
    '<defs><filter id="floorShadow" x="-30%" y="-40%" width="160%" height="190%"><feGaussianBlur stdDeviation="5"/></filter></defs>';
  art += poly([[0,0,-1],[18,0,-1],[18,10,-1],[0,10,-1]], '#0c2c24', 'none', 'filter="url(#floorShadow)" opacity=".65"');
  art += box(0,0,18,10,-.55,.55,'#c5d8ad','#6b9275','#577e65');
  art += poly([[0,0,0],[18,0,0],[18,0,2.1],[0,0,2.1]], '#83aa90', '#426e58');
  art += poly([[0,0,0],[0,10,0],[0,10,2.1],[0,0,2.1]], '#a5c4a3', '#537a62');
  for (let x = 0; x <= 18; x += 1) {
    art += poly([[x,0,0],[x,0,2.1]], 'none', '#6c967d');
  }
  const areas = zones.map((d, i) => ({
    name: d.name, color: colors[i % colors.length], x: 1 + (i % 3) * 5.1,
    y: 1 + Math.floor(i / 3) * 3.6
  }));
  areas.forEach(a => { art += poly(rect(a.x,a.y,4.7,3.2,.02), a.color, '#71967c', 'opacity=".53"'); });
  const racks = [];
  areas.forEach((a, i) => {
    for (let r = 0; r < 2; r++) racks.push({ x: a.x + .45, y: a.y + .45 + r * 1.45, color: a.color, i });
  });
  racks.sort((a,b) => a.x + a.y - b.x - b.y);
  racks.forEach(r => {
    art += box(r.x,r.y,3.7,.55,.08,1.25,'#ceddbd','#658570','#4d725e');
    for (let level = 0; level < 2; level++) {
      for (let k = 0; k < 6; k++) {
        const shade = ['#f5d48b','#d7e7bd','#f2ba84','#b9d9ca',r.color][(k + level + r.i) % 5];
        art += box(r.x + .13 + k * .59,r.y + .08,.42,.38,.35 + level * .49,.35,shade,shade,'#77937b');
      }
    }
  });
  for (let k = 0; k < 3; k++) {
    art += box(11.7 + k * 1.8,8.6,1.25,.65,.05,.75,'#e4d6a2','#7c9b7b','#61866d');
    art += box(12.2 + k * 1.8,8.65,.32,.35,.8,.35,'#91d6bd','#559c83','#467965');
  }
  areas.forEach(a => {
    const selected = state.zone === a.name;
    art += poly(rect(a.x,a.y,4.7,3.2,.04), 'transparent', selected ? '#f2ffbd' : 'transparent',
      'class="floor-zone" data-zone="' + esc(a.name) + '" tabindex="0" role="button" aria-label="' + esc(a.name) + '"');
  });
  return art + '</svg>';
}

function hero(data) {
  const depts = data.departments;
  const chosen = depts.find(d => d.name === state.zone) || depts[0];
  const index = chosen ? depts.indexOf(chosen) : 0;
  const store = $('store-select').value;
  const selectedStore = data.stores.find(s => s.store_id === store) || (data.stores.length === 1 ? data.stores[0] : null);
  const name = selectedStore ? selectedStore.city + ' store' : 'Store network';
  return '<section class="hero"><div class="hero-copy"><div class="hero-tag"><i></i> FLOOR VIEW</div>' +
    '<h2>' + esc(name) + '</h2><p>Explore department performance on an illustrative store floor.</p>' +
    (chosen ? '<div class="zone-detail"><i class="zone-dot" style="background:' + colors[index % colors.length] + '"></i><div><strong>' +
      esc(chosen.name) + '</strong><span>' + compact(chosen.revenue) + ' net revenue</span></div></div>' : '') +
    '</div><div class="floor-art">' + floorPlan(depts) + '<span class="art-note">Illustrative layout · select a zone</span></div></section>';
}

function spark(values) {
  if (values.length < 2) return '';
  const min = Math.min(...values), max = Math.max(...values), span = max - min || 1;
  const p = values.map((v,i) => (2 + i * 48 / (values.length - 1)).toFixed(1) + ',' + (20 - (v-min) * 16 / span).toFixed(1)).join(' ');
  return '<svg class="sparkline" viewBox="0 0 52 24" aria-hidden="true"><polyline points="' + p + '" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
}
function kpis(data) {
  const m = data.metrics, previous = data.previous;
  const cards = [
    ['Sales after refunds', 'wallet', 'revenue', compact(m.revenue), '#087d68', '#e0f3e8', 'Sales value after discounts and returns'],
    ['Completed purchases', 'receipt', 'sales', num(m.sales), '#487fa9', '#e4f0f8', 'Number of completed sales bills'],
    ['Store visitors', 'people', 'visitors', num(m.visitors), '#9a7131', '#faf0db', 'Visitors recorded by the simulator'],
    ['Returns', 'return', 'returns', num(m.returns), '#8b6cad', '#f1eafa', 'Purchases returned during this period'],
  ];
  return '<div class="section-label"><h2>Performance snapshot</h2><span>' + esc(data.anchor) + ' · IST</span></div><div class="kpi-grid">' +
    cards.map(([label, symbol, key, value, accent, tint, explanation]) => {
      const prev = previous && Number(previous[key]);
      const change = prev > 0 ? (Number(m[key]) - prev) / prev * 100 : null;
      const comparison = change === null ? 'Selected period' :
        '<span class="change ' + (change < 0 ? 'down' : '') + '">' + (change >= 0 ? '+' : '') + change.toFixed(1) + '%</span> vs prior period';
      return '<article class="kpi" style="--accent:' + accent + ';--tint:' + tint + '">' +
        (key === 'revenue' || key === 'sales' ? spark(data.series.map(s => Number(s[key]))) : '') +
        '<div class="kpi-top" title="' + esc(explanation) + '"><span class="kpi-icon">' + icon(symbol) + '</span>' + label + '</div>' +
        '<div class="kpi-value">' + value + '</div><div class="kpi-bottom">' + comparison + '</div></article>';
    }).join('') + '</div>';
}

function quickFindings(data) {
  const previous = data.previous;
  let salesTitle = 'Not enough history yet';
  let salesText = 'A comparison will appear after an earlier matching period is available.';
  if (previous && Number(previous.revenue) > 0) {
    const change = (Number(data.metrics.revenue) - Number(previous.revenue)) / Number(previous.revenue) * 100;
    salesTitle = 'Sales ' + (change >= 0 ? 'up ' : 'down ') + Math.abs(change).toFixed(1) + '%';
    salesText = 'Compared with the previous matching period.';
  }
  const inventory = data.inventory || [];
  const low = inventory.filter(lowStock).length;
  const out = inventory.filter(p => Number(p.stock) <= 0).length;
  const stockTitle = inventory.length ? (out ? out + ' products out of stock' : low ? low + ' products need restocking' : 'No low-stock products')
    : 'Stock data unavailable';
  const stockText = inventory.length ? (out ? 'Check these products first; no units are recorded on hand.' : low ? 'These products are at or below one quarter of target stock.' : 'Recorded stock is above the low-stock threshold.')
    : 'No inventory records are available for this selection.';
  const returns = Number(data.metrics.returns) || 0;
  const returnRate = Number(data.metrics.sales) > 0 ? (returns / Number(data.metrics.sales) * 100).toFixed(1) + '% of purchases' : 'No purchases recorded';
  return '<div class="section-label"><h2>Quick takeaways</h2><span>What the selected data says</span></div>' +
    '<div class="panel-grid quick-findings"><article class="panel"><span class="finding-label">Sales change</span><strong>' + esc(salesTitle) +
    '</strong><p>' + esc(salesText) + '</p></article><article class="panel"><span class="finding-label">Stock check</span><strong>' +
    esc(stockTitle) + '</strong><p>' + esc(stockText) + '</p></article><article class="panel"><span class="finding-label">Returns</span><strong>' +
    num(returns) + ' returned</strong><p>' + esc(returnRate) + ' during the selected period.</p></article></div>';
}

function chart(data) {
  const series = data.series;
  if (!series.length) return '<div class="empty">No sales data in this period.</div>';
  const w = 680, h = 220, left = 63, right = 15, top = 12, bottom = 34;
  const values = series.map(s => Number(s.revenue));
  const lo = Math.min(0, ...values), hi = Math.max(1, ...values);
  const range = hi - lo || 1, width = w - left - right, height = h - top - bottom;
  const x = i => left + (series.length === 1 ? width / 2 : i * width / (series.length - 1));
  const y = v => top + (hi - v) * height / range;
  const pts = values.map((v,i) => [x(i), y(v)]);
  let line = 'M' + pts[0].join(',');
  for (let i = 1; i < pts.length; i++) {
    const mid = (pts[i-1][0] + pts[i][0]) / 2;
    line += ' C' + mid + ',' + pts[i-1][1] + ' ' + mid + ',' + pts[i][1] + ' ' + pts[i].join(',');
  }
  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const v = lo + range * i / 4, yy = y(v);
    grid += '<line x1="' + left + '" x2="' + (w-right) + '" y1="' + yy + '" y2="' + yy + '" stroke="#e4ebe3" stroke-dasharray="3 4"/>' +
      '<text x="' + (left-8) + '" y="' + (yy+4) + '" text-anchor="end" fill="#708177" font-size="11">' + compact(v) + '</text>';
  }
  const step = Math.max(1, Math.ceil(series.length / 6));
  const labels = series.map((s,i) => {
    if (i % step !== 0) return '';
    const raw = String(s.label);
    const label = data.period === 'day' ? raw.slice(11,16) : raw.slice(5,10);
    return '<text x="' + x(i) + '" y="' + (h-10) + '" text-anchor="middle" fill="#708177" font-size="11">' + esc(label) + '</text>';
  }).join('');
  return '<div class="chart" id="revenue-chart"><svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="Sales trend">' +
    '<defs><linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#41a989" stop-opacity=".32"/><stop offset="1" stop-color="#41a989" stop-opacity=".02"/></linearGradient></defs>' +
    grid + '<path d="' + line + ' L' + pts[pts.length-1][0] + ',' + y(lo) + ' L' + pts[0][0] + ',' + y(lo) + ' Z" fill="url(#chartFill)"/>' +
    '<path d="' + line + '" fill="none" stroke="#13866d" stroke-width="3" stroke-linecap="round"/>' + labels +
    '<rect x="' + left + '" y="' + top + '" width="' + width + '" height="' + height + '" fill="transparent" data-chart-hit/></svg>' +
    '<div class="chart-tooltip" hidden></div></div>';
}
function mix(data) {
  const entries = data.departments.filter(d => Number(d.revenue) > 0);
  const total = entries.reduce((s,d) => s + Number(d.revenue), 0);
  if (!total) return '<div class="empty">No department revenue in this period.</div>';
  let offset = 0;
  const stops = entries.map((d,i) => {
    const start = offset; offset += Number(d.revenue) / total * 100;
    return colors[i % colors.length] + ' ' + start + '% ' + offset + '%';
  }).join(',');
  return '<div class="donut" style="background:conic-gradient(' + stops + ')"><div class="donut-center"><strong>' +
    entries.length + '</strong><span>departments</span></div></div><div class="mix-list">' +
    entries.map((d,i) => '<div class="mix-row"><i style="background:' + colors[i % colors.length] + '"></i><span>' +
      esc(d.name) + '</span><b>' + (Number(d.revenue) / total * 100).toFixed(0) + '%</b></div>').join('') + '</div>';
}
function charts(data) {
  return '<div class="panel-grid"><section class="panel"><div class="panel-head"><div><h2>Sales trend</h2><p>' +
    (data.period === 'day' ? 'Sales value by hour · IST' : 'Sales value by day · IST') +
    '</p></div><span class="legend-key"><i></i> Revenue</span></div>' + chart(data) +
    '</section><section class="panel"><div class="panel-head"><div><h2>Sales by department</h2><p>Each department’s share of sales value</p></div></div>' +
    mix(data) + '</section></div>';
}
function lowStock(item) { return Number(item.stock) <= Number(item.target) * .25; }
function productTable(products) {
  if (!products.length) return '<div class="empty">No product sales in this period.</div>';
  return '<div class="table-scroll"><table><thead><tr><th>Product</th><th>Department</th><th class="number">Units sold</th><th class="number">Sales value</th></tr></thead><tbody>' +
    products.map(p => '<tr><td><strong>' + esc(p.name) + '</strong><small>' + esc(p.brand) + '</small></td><td>' +
      esc(p.department) + '</td><td class="number">' + num(p.units) + '</td><td class="number">' + money(p.revenue) + '</td></tr>').join('') +
    '</tbody></table></div>';
}
function watch(data) {
  const low = data.inventory.filter(lowStock).slice(0, 5);
  return '<section class="panel"><div class="panel-head"><div><h2>Products to restock</h2><p>Products with one quarter or less of their target stock</p></div></div>' +
    (low.length ? low.map(p => '<div class="stock-row"><span class="stock-icon">' + icon('alert') + '</span><div class="stock-text"><strong>' +
      esc(p.name) + '</strong><span>' + esc(p.department) + '</span></div><span class="stock-num">' + num(p.stock) + ' left</span></div>').join('') :
      '<div class="empty">No low-stock products in the latest records.</div>') + '</section>';
}
function detailPanels(data) {
  return '<div class="panel-grid"><section class="panel"><div class="panel-head"><div><h2>Top products</h2><p>Ranked by net revenue</p></div></div>' +
    productTable(data.products.slice(0, 5)) + '</section>' + watch(data) + '</div>';
}
function inventoryTable(data, search = '') {
  const term = search.toLowerCase();
  const items = data.inventory.filter(p => [p.name,p.brand,p.department,p.sku].join(' ').toLowerCase().includes(term));
  if (!items.length) return '<div class="empty">No matching inventory records.</div>';
  return '<div class="table-scroll"><table><thead><tr><th>Product</th><th>Department</th><th class="number">Stock</th><th class="number">Target</th><th>Status</th></tr></thead><tbody>' +
    items.map(p => '<tr><td><strong>' + esc(p.name) + '</strong><small>' + esc(p.brand) + ' · ' + esc(p.sku) + '</small></td><td>' +
      esc(p.department) + '</td><td class="number">' + num(p.stock) + '</td><td class="number">' + num(p.target) +
      '</td><td><span class="stock-pill ' + (lowStock(p) ? 'low' : '') + '">' + (Number(p.stock) === 0 ? 'Out of stock' : lowStock(p) ? 'Low stock' : 'In stock') +
      '</span></td></tr>').join('') + '</tbody></table></div>';
}
function inventoryPage(data) {
  const low = data.inventory.filter(lowStock).length;
  const stock = data.inventory.reduce((s,p) => s + Number(p.stock), 0);
  return '<div class="kpi-grid">' + [['Products',num(data.inventory.length),'box'],['Units on hand',num(stock),'layers'],['Low stock',num(low),'alert']].map(([label,value,symbol]) =>
    '<article class="kpi" style="--accent:#087d68;--tint:#e0f3e8"><div class="kpi-top"><span class="kpi-icon">' + icon(symbol) + '</span>' + label +
    '</div><div class="kpi-value">' + value + '</div><div class="kpi-bottom">Latest stock records</div></article>').join('') +
    '</div><section class="panel table-panel"><div class="panel-head"><div><h2>Product inventory</h2><p>Latest recorded stock · low at 25% of target</p></div>' +
    '<label class="search">' + icon('search') + '<input id="inventory-search" placeholder="Search products" aria-label="Search inventory"></label></div>' +
    '<div id="inventory-table">' + inventoryTable(data) + '</div></section>';
}
function paymentPanel(data) {
  const total = data.payments.reduce((s,p) => s + Number(p.sales), 0);
  return '<section class="panel table-panel"><div class="panel-head"><div><h2>Payment methods</h2><p>Share of sales bills</p></div></div><div class="mix-list">' +
    data.payments.map((p,i) => '<div class="mix-row"><i style="background:' + colors[i % colors.length] + '"></i><span>' + esc(p.name) +
      '</span><b>' + (total ? (Number(p.sales) / total * 100).toFixed(1) : 0) + '% · ' + num(p.sales) + ' bills</b></div>').join('') +
    '</div><p class="muted">Average bill after returns · ' + money(data.metrics.average_bill) + '</p></section>';
}
function salesHighlights(data) {
  const m = data.metrics;
  const items = (data.products || []).reduce((sum, product) => sum + Number(product.units || 0), 0);
  const busiest = (data.series || []).reduce((best, point) => !best || Number(point.revenue) > Number(best.revenue) ? point : best, null);
  const rawLabel = busiest ? String(busiest.label) : '';
  const busiestLabel = !busiest ? 'No sales yet' : data.period === 'day' ? rawLabel.slice(11, 16) + ' IST' : rawLabel.slice(5, 10);
  const returnRate = Number(m.sales) > 0 ? (Number(m.returns) / Number(m.sales) * 100).toFixed(1) + '%' : '—';
  const cards = [
    ['Average bill', money(m.average_bill), 'Average value per completed purchase'],
    ['Items sold', num(items), 'Units sold across the selected period'],
    [data.period === 'day' ? 'Busiest hour' : 'Best sales day', busiestLabel, 'Time bucket with the highest sales value'],
    ['Return rate', returnRate, 'Returned purchases as a share of completed purchases'],
  ];
  return '<div class="section-label"><h2>Sales details</h2><span>For the selected period</span></div><div class="kpi-grid sales-highlights">' +
    cards.map(([label, value, explanation]) => '<article class="kpi" style="--accent:#087d68;--tint:#e0f3e8"><div class="kpi-top" title="' +
      esc(explanation) + '">' + label + '</div><div class="kpi-value">' + value + '</div></article>').join('') + '</div>';
}
function aiPage() {
  return '<section class="panel ai-card"><div><div class="ai-orb">' + icon('spark') + '</div><h2>AI insights · Coming soon</h2>' +
    '<p>Once the forecasting model is trained, this space will show demand predictions, actual results and forecast accuracy.</p>' +
    '<div class="ai-features"><span>Demand forecasts</span><span>Actual vs predicted</span><span>Model accuracy</span></div></div></section>';
}

const istTime = value => value ? new Intl.DateTimeFormat('en-IN', {
  timeZone: 'Asia/Kolkata', dateStyle: 'medium', timeStyle: 'short'
}).format(new Date(value)) : '—';
function eventDescription(event) {
  const d = event.details || {};
  if (event.kind === 'policy') return (d.source || 'Rules') + ' · ' + (d.policy?.reason || '');
  if (event.kind === 'shift_plan') return (d.shifts || []).map(s =>
    s.start + ':00–' + s.end + ':00 · ' + s.cashiers + ' cashiers, ' + s.floor + ' floor staff').join(' | ');
  if (event.kind === 'discount') return (d.product || d.sku) + ' · ' + d.percent + '% offer';
  if (event.kind === 'offer_ended') return d.product || d.sku || '';
  if (event.kind === 'shortage') return (d.product || d.sku) + ' · ' + num(d.stock) + ' on hand';
  if (event.kind === 'approved') return (d.order_id || '') + ' · ' + money(Number(d.amount_paise) / 100);
  return (d.product || d.sku || '') + (d.quantity ? ' · ' + num(d.quantity) + ' units' : '') +
    (d.total_paise ? ' · ' + money(Number(d.total_paise) / 100) : '');
}
function companyPage(data) {
  const company = data.company;
  if (!company || !company.snapshots.length) return '<section class="panel ai-card"><div><div class="ai-orb">' +
    icon('layers') + '</div><h2>Company simulation is ready to connect</h2><p>No company hours are stored for this selection yet. ' +
    'Run the company simulation to populate this view.</p></div></section>';
  const snapshots = company.snapshots, sum = key => snapshots.reduce((n,s) => n + Number(s.summary[key] || 0), 0);
  const totals = [
    ['Estimated cash', money(sum('cash_paise') / 100), 'wallet'],
    ['Estimated profit', money(sum('operating_result_paise') / 100), 'chart'],
    ['Orders on the way', num(sum('open_orders')), 'box'],
    ['Staff planned', num(sum('cashiers') + sum('floor_staff')), 'people'],
  ];
  const departments = [...new Set(company.events.map(e => e.department))].sort();
  const timeline = events => events.length ? events.map(e => '<div class="event-row"><span class="event-dept">' +
    esc(e.department) + '</span><div><strong>' + esc(e.title) + '</strong><p>' + esc(eventDescription(e)) +
    '</p><small>' + esc(e.store_id) + ' · ' + esc(istTime(e.hour_start)) + ' IST</small></div></div>').join('') :
    '<div class="empty">No decisions in this period.</div>';
  const orders = company.orders.length ? '<div class="table-scroll"><table><thead><tr><th>Product</th><th>Branch</th><th>Supplier</th><th>Due</th>' +
    '<th class="number">Units</th><th class="number">Value</th><th>Status</th></tr></thead><tbody>' +
    company.orders.map(o => '<tr><td><strong>' + esc(o.product_name) + '</strong><small>' + esc(o.order_id) +
    '</small></td><td>' + esc(o.store_id) + '</td><td>' + esc(o.supplier_name) + '</td><td>' + esc(istTime(o.due_at)) +
    '</td><td class="number">' + num(o.quantity) + '</td><td class="number">' +
    money(Number(o.total_paise) / 100) + '</td><td><span class="stock-pill ' + (o.status === 'REJECTED' ? 'low' : '') +
    '">' + esc(o.status) + '</span></td></tr>').join('') + '</tbody></table></div>' : '<div class="empty">No purchase orders yet.</div>';
  return '<div class="section-label"><h2>Company position</h2><span>Latest state · ' + snapshots.length + ' branches</span></div>' +
    '<div class="kpi-grid">' + totals.map(([label,value,symbol]) => '<article class="kpi" style="--accent:#087d68;--tint:#e0f3e8">' +
      '<div class="kpi-top" title="' + esc(({ 'Estimated cash': 'Simulated cash available across the selected branches', 'Estimated profit': 'Revenue minus estimated goods, staff and waste costs', 'Orders on the way': 'Approved purchase orders not yet received', 'Staff planned': 'Cashiers and floor staff planned in the latest snapshots' })[label]) + '"><span class="kpi-icon">' + icon(symbol) + '</span>' + label + '</div><div class="kpi-value">' +
      value + '</div><div class="kpi-bottom">Across latest branch records</div></article>').join('') + '</div>' +
    '<section class="panel table-panel"><div class="panel-head"><div><h2>Branch operations</h2><p>Since company simulation started</p></div></div>' +
    '<div class="table-scroll"><table><thead><tr><th>Branch</th><th class="number">Revenue</th><th class="number">Wages</th>' +
    '<th class="number">Waste</th><th>Manager mode</th></tr></thead><tbody>' + snapshots.map(s => '<tr><td><strong>' +
      esc(s.store_id) + '</strong><small>' + esc(istTime(s.hour_start)) + ' IST</small></td><td class="number">' +
      money(s.summary.revenue_paise / 100) + '</td><td class="number">' + money(s.summary.wages_paise / 100) +
      '</td><td class="number">' + money(s.summary.waste_paise / 100) + '</td><td>' + esc(s.summary.policy_source) +
      '</td></tr>').join('') + '</tbody></table></div></section>' +
    '<div class="panel-grid"><section class="panel"><div class="panel-head"><div><h2>Department activity</h2>' +
    '<p>Latest 100 decisions in the selected period</p></div><label class="select-wrap"><select id="department-filter" aria-label="Department">' +
    '<option value="">All departments</option>' + departments.map(d => '<option>' + esc(d) + '</option>').join('') +
    '</select></label></div><div id="event-list">' + timeline(company.events) + '</div></section>' +
    '<section class="panel"><div class="panel-head"><div><h2>Operating costs</h2><p>Estimated since activation</p></div></div>' +
    [['Purchasing', 'purchases_paise'], ['Cost of goods', 'cogs_paise'], ['Wages', 'wages_paise'], ['Waste', 'waste_paise']]
      .map(([label,key]) => '<div class="mix-row cost-row"><span>' + label + '</span><b>' + money(sum(key) / 100) + '</b></div>').join('') +
    '</section></div><section class="panel table-panel"><div class="panel-head"><div><h2>Purchase orders</h2>' +
    '<p>Latest 50 orders across selected branches</p></div></div>' + orders + '</section>';
}

function bindContent() {
  const departmentFilter = $('department-filter');
  if (departmentFilter) {
    departmentFilter.addEventListener('change', () => {
      const events = state.data.company.events.filter(e => !departmentFilter.value || e.department === departmentFilter.value);
      $('event-list').innerHTML = events.length ? events.map(e => '<div class="event-row"><span class="event-dept">' +
        esc(e.department) + '</span><div><strong>' + esc(e.title) + '</strong><p>' + esc(eventDescription(e)) +
        '</p><small>' + esc(e.store_id) + ' · ' + esc(istTime(e.hour_start)) + ' IST</small></div></div>').join('') :
        '<div class="empty">No matching decisions.</div>';
    });
  }
  document.querySelectorAll('[data-zone]').forEach(el => {
    const select = () => { state.zone = el.dataset.zone; render(); };
    el.addEventListener('click', select);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(); } });
  });
  const search = $('inventory-search');
  if (search) search.addEventListener('input', () => { $('inventory-table').innerHTML = inventoryTable(state.data, search.value); });
  const chartEl = $('revenue-chart');
  if (chartEl) {
    const hit = chartEl.querySelector('[data-chart-hit]'), tip = chartEl.querySelector('.chart-tooltip');
    hit.addEventListener('pointermove', e => {
      const box = hit.getBoundingClientRect(), list = state.data.series;
      const index = Math.max(0, Math.min(list.length-1, Math.round((e.clientX-box.left) / box.width * (list.length-1))));
      const s = list[index], label = String(s.label).replace('T',' ').slice(0,16);
      tip.textContent = label + ' · ' + money(s.revenue);
      tip.hidden = false;
      tip.style.left = Math.max(0, Math.min(chartEl.clientWidth-tip.offsetWidth, e.clientX-chartEl.getBoundingClientRect().left+8)) + 'px';
      tip.style.top = '4px';
    });
    hit.addEventListener('pointerleave', () => { tip.hidden = true; });
  }
}
function render() {
  const d = state.data;
  if (!d) return;
  if (state.view === 'overview') $('content').innerHTML = hero(d) + kpis(d) + quickFindings(d) + watch(d);
  if (state.view === 'sales') $('content').innerHTML = salesHighlights(d) + charts(d) + '<section class="panel table-panel"><div class="panel-head"><div><h2>Product sales</h2><p>Units sold and sales value, highest value first</p></div></div>' + productTable(d.products) + '</section>' + paymentPanel(d);
  if (state.view === 'inventory') $('content').innerHTML = inventoryPage(d);
  if (state.view === 'company') $('content').innerHTML = companyPage(d);
  if (state.view === 'ai') $('content').innerHTML = aiPage();
  bindContent();
}
function navigate(view) {
  const previousView = state.view;
  state.view = view;
  const [crumb, title, subtitle] = views[view];
  $('crumb').textContent = crumb; $('page-title').textContent = title; $('page-subtitle').textContent = subtitle;
  $('filters').hidden = view === 'ai';
  $('filters').style.display = view === 'ai' ? 'none' : '';
  document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  if (view !== previousView) {
    if (view === 'company') {
      // Company view needs an unfiltered fetch so its selector can list only
      // branches that have company simulation snapshots.
      $('store-select').value = '';
    }
    if (view === 'ai') render();
    else load();
  } else {
    render();
  }
  window.scrollTo({ top: 0, behavior: 'instant' });
}
async function load() {
  const request = ++state.request;
  $('refresh').classList.add('spinning');
  const store = $('store-select').value, period = $('period-select').value;
  try {
    const response = await fetch('/api/dashboard?' + new URLSearchParams({ store, period, view: state.view }));
    const data = await response.json();
    if (request !== state.request) return;
    if (!response.ok) throw new Error(data.error || 'Could not load data.');
    state.data = data;
    const companyIds = new Set((data.company?.snapshots || []).map(s => s.store_id));
    const visibleStores = state.view === 'company'
      ? data.stores.filter(s => companyIds.has(s.store_id))
      : data.stores;
    const allLabel = state.view === 'company' ? 'All company branches' : 'All stores';
    $('store-select').innerHTML = '<option value="">' + allLabel + '</option>' + visibleStores.map(s =>
      '<option value="' + esc(s.store_id) + '">' + esc(s.city) + ' · ' + esc(s.store_id) + '</option>').join('');
    $('store-select').value = visibleStores.some(s => s.store_id === store) ? store : '';
    const demo = data.mode === 'demo';
    $('source-badge').className = 'source-badge' + (demo ? ' demo' : '');
    $('source-badge').innerHTML = '<i></i> ' + (demo ? 'Sample data' : 'Supabase connected');
    $('connection-title').textContent = demo ? 'Demo mode' : 'Supabase connected';
    $('connection-detail').textContent = demo ? 'Illustrative sample data' : 'Retail data source';
    $('connection-dot').style.background = demo ? '#e0a54e' : '';
    $('freshness').textContent = data.updated ? 'Last ingested ' + new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata', dateStyle: 'medium', timeStyle: 'short'
    }).format(new Date(data.updated)) + ' IST' : 'No ingestion recorded';
    $('notice').hidden = true;
    render();
  } catch (error) {
    if (request !== state.request) return;
    $('notice').textContent = error.message;
    $('notice').hidden = false;
    $('source-badge').className = 'source-badge error';
    $('source-badge').innerHTML = '<i></i> Data unavailable';
    $('connection-title').textContent = 'Data unavailable';
    $('connection-detail').textContent = 'Refresh to try again';
    $('connection-dot').style.background = '#d8896c';
    if (!state.data) $('content').innerHTML = '<div class="loading-card">Dashboard data is unavailable. Use refresh to try again.</div>';
  } finally {
    if (request === state.request) $('refresh').classList.remove('spinning');
  }
}
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => navigate(b.dataset.view)));
$('store-select').addEventListener('change', () => { state.zone = ''; load(); });
$('period-select').addEventListener('change', load);
$('refresh').addEventListener('click', load);
load();
setInterval(() => { if (!document.hidden && state.view !== 'ai') load(); }, 60000);
