"""
Build a self-contained interactive HTML dashboard mirroring the Power BI report.
Loads CSVs, embeds them inline as JSON, renders with Plotly.js (CDN).
"""
from __future__ import annotations
import json, os
import pandas as pd

DATA = "/sessions/inspiring-sweet-hopper/mnt/Australian Property Market Dashboard/data"
OUT  = "/sessions/inspiring-sweet-hopper/mnt/Australian Property Market Dashboard/dashboard"
os.makedirs(OUT, exist_ok=True)

state    = pd.read_csv(f"{DATA}/dim_state.csv")
date     = pd.read_csv(f"{DATA}/dim_date.csv")
rppi     = pd.read_csv(f"{DATA}/fact_rppi.csv")
dwell    = pd.read_csv(f"{DATA}/fact_dwelling_values.csv")
rent     = pd.read_csv(f"{DATA}/fact_rent_yield.csv")
income   = pd.read_csv(f"{DATA}/fact_household_income.csv")
afford   = pd.read_csv(f"{DATA}/fact_affordability.csv")
loans    = pd.read_csv(f"{DATA}/fact_lending.csv")

payload = {
    "state":  state.to_dict(orient="records"),
    "rppi":   rppi.to_dict(orient="records"),
    "dwell":  dwell.to_dict(orient="records"),
    "rent":   rent.to_dict(orient="records"),
    "income": income.to_dict(orient="records"),
    "afford": afford.to_dict(orient="records"),
    "loans":  loans.to_dict(orient="records"),
}

html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Australian Property Market Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {
    --bg:#F3F2F1; --card:#FFFFFF; --ink:#252423; --muted:#605E5C;
    --accent:#118DFF; --line:#E6E6E6;
    --green:#2E8B57; --red:#C73E1D; --amber:#E0A800;
  }
  * { box-sizing:border-box; }
  body {
    margin:0; background:var(--bg);
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
    color:var(--ink);
  }
  header {
    background:linear-gradient(90deg,#0078D4 0%, #1B5E9F 100%);
    color:#fff; padding:18px 28px;
  }
  header h1 { margin:0; font-size:20px; font-weight:600; letter-spacing:.2px; }
  header p  { margin:4px 0 0; opacity:.85; font-size:13px; }
  nav {
    background:var(--card); padding:0 28px;
    border-bottom:1px solid var(--line); display:flex; gap:4px;
  }
  nav button {
    background:none; border:none; padding:14px 18px; cursor:pointer;
    font-size:13.5px; color:var(--muted); border-bottom:3px solid transparent;
    font-weight:600;
  }
  nav button:hover { color:var(--ink); }
  nav button.active { color:var(--accent); border-color:var(--accent); }
  main { padding:20px 28px; }
  .grid { display:grid; gap:14px; }
  .kpi-row { grid-template-columns: repeat(4, 1fr); }
  .kpi {
    background:var(--card); border:1px solid var(--line);
    border-radius:8px; padding:14px 18px;
  }
  .kpi .label { color:var(--muted); font-size:12px; font-weight:600;
                text-transform:uppercase; letter-spacing:.4px; }
  .kpi .value { font-size:26px; font-weight:700; margin:6px 0 4px; }
  .kpi .sub   { font-size:12px; color:var(--accent); font-weight:600; }
  .row-2 { grid-template-columns: 1fr 1fr; }
  .row-58 { grid-template-columns: 5fr 7fr; }
  .row-1  { grid-template-columns: 1fr; }
  .card {
    background:var(--card); border:1px solid var(--line);
    border-radius:8px; padding:14px 16px 8px;
  }
  .card h3 {
    margin:0 0 8px; font-size:13.5px; font-weight:600;
    color:var(--ink);
  }
  .card .sub { font-size:11.5px; color:var(--muted); margin-bottom:8px; }
  .page { display:none; }
  .page.active { display:block; }
  .filters {
    background:var(--card); border:1px solid var(--line);
    border-radius:8px; padding:10px 14px; display:flex; gap:14px;
    align-items:center; margin-bottom:14px;
  }
  .filters label { font-size:12.5px; color:var(--muted); font-weight:600; }
  .filters select {
    border:1px solid var(--line); padding:6px 10px; border-radius:4px;
    font-size:13px; background:#fff;
  }
  footer {
    text-align:center; color:var(--muted); font-size:12px; padding:18px;
  }
  .plot { width:100%; height:340px; }
  .plot-tall { height:420px; }
</style>
</head>
<body>
<header>
  <h1>Australian Property Market Dashboard</h1>
  <p>National + state breakdown · ABS RPPI · ABS Dwelling Values · CoreLogic / SQM yields · 2014Q1 – 2025Q1</p>
</header>
<nav>
  <button class="active" data-page="overview">Overview</button>
  <button data-page="prices">Median Price Trends</button>
  <button data-page="yield">Rental Yield</button>
  <button data-page="afford">Affordability</button>
</nav>
<main>
  <div class="filters">
    <label>State filter</label>
    <select id="stateFilter">
      <option value="ALL">All states</option>
    </select>
    <label>Quarter snapshot</label>
    <select id="quarterFilter"></select>
  </div>

  <section class="page active" id="page-overview">
    <div class="grid kpi-row" id="kpiRow"></div>
    <div class="grid row-58" style="margin-top:14px;">
      <div class="card"><h3>Median Dwelling Price by State</h3>
        <div class="sub">Selected quarter</div><div id="ovBars" class="plot"></div></div>
      <div class="card"><h3>8-Capitals Property Price Index</h3>
        <div class="sub">ABS RPPI · Sep-2003 = 100</div><div id="ovIndex" class="plot"></div></div>
    </div>
    <div class="grid row-2" style="margin-top:14px;">
      <div class="card"><h3>Yield vs Affordability</h3>
        <div class="sub">Each bubble = state, selected quarter</div>
        <div id="ovScatter" class="plot"></div></div>
      <div class="card"><h3>New Loan Commitments</h3>
        <div class="sub">Quarterly, by state · AUD billions</div>
        <div id="ovLending" class="plot"></div></div>
    </div>
  </section>

  <section class="page" id="page-prices">
    <div class="grid row-1">
      <div class="card"><h3>Capital City Price Index Over Time</h3>
        <div class="sub">ABS 6416.0 · indexed Sep-2003 = 100</div>
        <div id="prTrend" class="plot plot-tall"></div></div>
    </div>
    <div class="grid row-2" style="margin-top:14px;">
      <div class="card"><h3>YoY Change — selected quarter vs same quarter last year</h3>
        <div id="prYoY" class="plot"></div></div>
      <div class="card"><h3>Median Dwelling Price ($'000)</h3>
        <div class="sub">Quarterly, by state</div>
        <div id="prMedianTrend" class="plot"></div></div>
    </div>
  </section>

  <section class="page" id="page-yield">
    <div class="grid row-1">
      <div class="card"><h3>Gross Rental Yield Over Time</h3>
        <div class="sub">By state · gross yield = annual rent / median price</div>
        <div id="yiTrend" class="plot plot-tall"></div></div>
    </div>
    <div class="grid row-2" style="margin-top:14px;">
      <div class="card"><h3>Median Weekly Rent vs Yield</h3>
        <div class="sub">Selected quarter</div>
        <div id="yiScatter" class="plot"></div></div>
      <div class="card"><h3>Yield Ranking</h3>
        <div class="sub">Selected quarter</div>
        <div id="yiBars" class="plot"></div></div>
    </div>
  </section>

  <section class="page" id="page-afford">
    <div class="grid row-1">
      <div class="card"><h3>Price-to-Income Ratio Over Time</h3>
        <div class="sub">Demographia method · 3 = affordable, 5+ = severely unaffordable</div>
        <div id="afTrend" class="plot plot-tall"></div></div>
    </div>
    <div class="grid row-2" style="margin-top:14px;">
      <div class="card"><h3>PTI by State</h3>
        <div class="sub">Selected quarter</div>
        <div id="afBars" class="plot"></div></div>
      <div class="card"><h3>Income vs Dwelling Price</h3>
        <div class="sub">Selected quarter — dashed lines show 3×, 5×, 7× multiples</div>
        <div id="afScatter" class="plot"></div></div>
    </div>
  </section>
</main>
<footer>
  Built with Plotly.js · Data: ABS, RBA, CoreLogic, SQM Research · This is a portfolio demo
</footer>

<script id="payload" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById('payload').textContent);

// --- Palette ---
const PBI_BG    = '#F3F2F1';
const PBI_CARD  = '#FFFFFF';
const PBI_INK   = '#252423';
const PBI_MUTED = '#605E5C';
const PBI_ACCENT= '#118DFF';
const STATE_ORDER = ['NSW','VIC','QLD','SA','WA','TAS','NT','ACT'];
const STATE_COLOR = {NSW:'#118DFF',VIC:'#12239E',QLD:'#E66C37',SA:'#6B007B',
                     WA:'#E044A7',TAS:'#744DA9',NT:'#D9B300',ACT:'#00B7C3'};
const STATE_TO_CAP = {NSW:'Sydney',VIC:'Melbourne',QLD:'Brisbane',SA:'Adelaide',
                      WA:'Perth',TAS:'Hobart',NT:'Darwin',ACT:'Canberra'};

const PLOT_LAYOUT = {
  paper_bgcolor: PBI_CARD, plot_bgcolor: PBI_CARD,
  font: { family:'Segoe UI, Arial', color: PBI_INK, size: 11 },
  margin: { l:48, r:18, t:8, b:42 },
  xaxis:{ gridcolor:'#EDEBE9', zerolinecolor:'#EDEBE9', tickcolor:'#EDEBE9' },
  yaxis:{ gridcolor:'#EDEBE9', zerolinecolor:'#EDEBE9', tickcolor:'#EDEBE9' },
  legend:{ orientation:'h', y:-0.18, x:0, font:{size:10}, bgcolor:'rgba(0,0,0,0)'},
  hoverlabel:{ bgcolor:'#fff', bordercolor:'#D2D0CE', font:{family:'Segoe UI'} }
};
const CFG = { displayModeBar:false, responsive:true };
function fmtAUD(v){ if (v>=1e6) return '$'+(v/1e6).toFixed(2)+'M';
                    if (v>=1e3) return '$'+(v/1e3).toFixed(0)+'K';
                    return '$'+v.toFixed(0); }

// --- Filter setup ---
const allQuarters = [...new Set(DATA.rppi.map(r=>r.quarter_label))].sort();
const stateFilter   = document.getElementById('stateFilter');
const quarterFilter = document.getElementById('quarterFilter');
STATE_ORDER.forEach(s => stateFilter.innerHTML += `<option value="${s}">${s}</option>`);
allQuarters.forEach(q => quarterFilter.innerHTML +=
   `<option value="${q}" ${q==='2024Q4'?'selected':''}>${q}</option>`);

stateFilter.addEventListener('change', renderAll);
quarterFilter.addEventListener('change', renderAll);

// --- Page tabs ---
document.querySelectorAll('nav button').forEach(b=>{
  b.onclick = ()=>{
    document.querySelectorAll('nav button').forEach(x=>x.classList.remove('active'));
    document.querySelectorAll('.page').forEach(x=>x.classList.remove('active'));
    b.classList.add('active');
    document.getElementById('page-'+b.dataset.page).classList.add('active');
    // Resize plots in the now-visible page so Plotly recomputes layout.
    window.dispatchEvent(new Event('resize'));
  };
});

// --- Renderers ---
function filterStates(rows){
  const s = stateFilter.value;
  return s==='ALL' ? rows : rows.filter(r=>r.state_code===s);
}

function renderKPIs(){
  const q = quarterFilter.value;
  const dq = filterStates(DATA.dwell.filter(r=>r.quarter_label===q));
  const rq = filterStates(DATA.rent.filter(r=>r.quarter_label===q));
  const aq = filterStates(DATA.afford.filter(r=>r.quarter_label===q));
  const lq = filterStates(DATA.loans.filter(r=>r.quarter_label===q));
  const dpy= filterStates(DATA.dwell.filter(r=>r.quarter_label===
    (parseInt(q.slice(0,4))-1)+q.slice(4)));

  const med = dq.reduce((s,r)=>s+r.median_dwelling_price_aud,0)/Math.max(dq.length,1);
  const medPrev = dpy.reduce((s,r)=>s+r.median_dwelling_price_aud,0)/Math.max(dpy.length,1);
  const yoy = medPrev? ((med/medPrev-1)*100):0;
  const yld = rq.reduce((s,r)=>s+r.gross_rental_yield_pct,0)/Math.max(rq.length,1);
  const pti = aq.reduce((s,r)=>s+r.price_to_income_ratio,0)/Math.max(aq.length,1);
  const lend= lq.reduce((s,r)=>s+r.new_loan_commitments_aud_m,0)/1000;

  const cards = [
    {l:'Median Dwelling Price', v:fmtAUD(med),
     s:(yoy>=0?'+':'')+yoy.toFixed(1)+'% YoY',
     c:yoy>=0?'var(--green)':'var(--red)'},
    {l:'Gross Rental Yield', v:yld.toFixed(2)+'%', s:'Average across selection', c:'var(--accent)'},
    {l:'Price-to-Income',    v:pti.toFixed(1)+'x', s:'Demographia method',     c:'var(--amber)'},
    {l:'New Lending', v:'$'+lend.toFixed(1)+'B', s:'Selected quarter',          c:'var(--accent)'},
  ];
  document.getElementById('kpiRow').innerHTML = cards.map(c=>
    `<div class="kpi"><div class="label">${c.l}</div>
      <div class="value">${c.v}</div>
      <div class="sub" style="color:${c.c}">${c.s}</div></div>`).join('');
}

function renderOverview(){
  const q = quarterFilter.value;
  const dq = filterStates(DATA.dwell.filter(r=>r.quarter_label===q))
              .sort((a,b)=>a.median_dwelling_price_aud-b.median_dwelling_price_aud);
  Plotly.react('ovBars', [{
    type:'bar', orientation:'h',
    x: dq.map(r=>r.median_dwelling_price_aud/1000),
    y: dq.map(r=>r.state_code),
    marker:{color: dq.map(r=>STATE_COLOR[r.state_code])},
    text: dq.map(r=>'$'+(r.median_dwelling_price_aud/1000).toFixed(0)+'K'),
    textposition:'outside', cliponaxis:false,
    hovertemplate:'%{y}: $%{x:,.0f}K<extra></extra>'
  }], {...PLOT_LAYOUT, xaxis:{...PLOT_LAYOUT.xaxis, title:'AUD \\'000'}}, CFG);

  // 8-Capitals index
  const idx = DATA.rppi.filter(r=>r.capital_city==='8-Capitals')
    .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
  Plotly.react('ovIndex',[{
    type:'scatter', mode:'lines', fill:'tozeroy',
    x: idx.map(r=>r.quarter_label), y: idx.map(r=>r.rppi_index),
    line:{color:PBI_ACCENT, width:2.5}, fillcolor:'rgba(17,141,255,0.15)',
    hovertemplate:'%{x}: %{y:.1f}<extra></extra>'
  }], {...PLOT_LAYOUT, yaxis:{...PLOT_LAYOUT.yaxis, title:'Index', rangemode:'tozero'}}, CFG);

  // Scatter yield vs PTI
  const yq = DATA.rent.filter(r=>r.quarter_label===q);
  const aq = DATA.afford.filter(r=>r.quarter_label===q);
  const merged = yq.map(r=>({...r, ...aq.find(a=>a.state_code===r.state_code)}));
  Plotly.react('ovScatter',[{
    type:'scatter', mode:'markers+text',
    x: merged.map(r=>r.price_to_income_ratio),
    y: merged.map(r=>r.gross_rental_yield_pct),
    text: merged.map(r=>r.state_code), textposition:'top center',
    marker:{ size:24, color: merged.map(r=>STATE_COLOR[r.state_code]),
             line:{color:'#fff', width:2}, opacity:0.95 },
    hovertemplate:'%{text}<br>PTI %{x:.1f}x<br>Yield %{y:.2f}%<extra></extra>'
  }], {...PLOT_LAYOUT,
       xaxis:{...PLOT_LAYOUT.xaxis, title:'Price-to-income (lower = more affordable)'},
       yaxis:{...PLOT_LAYOUT.yaxis, title:'Gross yield (%)'}}, CFG);

  // Stacked lending
  const traces = STATE_ORDER.map(s=>{
    const rows = filterStates(DATA.loans).filter(r=>r.state_code===s)
                 .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
    return { type:'bar', name:s,
             x: rows.map(r=>r.quarter_label),
             y: rows.map(r=>r.new_loan_commitments_aud_m/1000),
             marker:{color: STATE_COLOR[s]} };
  });
  Plotly.react('ovLending', traces,
    {...PLOT_LAYOUT, barmode:'stack',
     yaxis:{...PLOT_LAYOUT.yaxis, title:'AUD billion'}}, CFG);
}

function renderPrices(){
  const q = quarterFilter.value;
  const caps = ['Sydney','Melbourne','Brisbane','Adelaide','Perth','Hobart','Darwin','Canberra'];
  const sel  = stateFilter.value;
  const showCaps = sel==='ALL' ? caps : [STATE_TO_CAP[sel]];
  const traces = showCaps.map(c=>{
    const rows = DATA.rppi.filter(r=>r.capital_city===c)
                 .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
    const stateCode = Object.keys(STATE_TO_CAP).find(k=>STATE_TO_CAP[k]===c);
    return { type:'scatter', mode:'lines', name:c,
             x: rows.map(r=>r.quarter_label),
             y: rows.map(r=>r.rppi_index),
             line:{ width:2.2, color:STATE_COLOR[stateCode] }};
  });
  Plotly.react('prTrend', traces,
    {...PLOT_LAYOUT, yaxis:{...PLOT_LAYOUT.yaxis, title:'Index (Sep-2003 = 100)'}}, CFG);

  // YoY change
  const py = (parseInt(q.slice(0,4))-1)+q.slice(4);
  const yoy = caps.map(c=>{
    const cv = DATA.rppi.find(r=>r.capital_city===c && r.quarter_label===q)?.rppi_index;
    const pv = DATA.rppi.find(r=>r.capital_city===c && r.quarter_label===py)?.rppi_index;
    return { city:c, value: pv? ((cv/pv-1)*100):0 };
  }).sort((a,b)=>a.value-b.value);
  Plotly.react('prYoY',[{
    type:'bar', orientation:'h',
    x: yoy.map(r=>r.value), y: yoy.map(r=>r.city),
    marker:{ color: yoy.map(r=>r.value>=0?'#2E8B57':'#C73E1D') },
    text: yoy.map(r=>(r.value>=0?'+':'')+r.value.toFixed(1)+'%'),
    textposition:'outside', cliponaxis:false,
    hovertemplate:'%{y}: %{x:.2f}%<extra></extra>'
  }], {...PLOT_LAYOUT, xaxis:{...PLOT_LAYOUT.xaxis, title:'YoY %'}}, CFG);

  // Median dwelling price trend by state
  const states = sel==='ALL' ? STATE_ORDER : [sel];
  const tr2 = states.map(s=>{
    const rows = DATA.dwell.filter(r=>r.state_code===s)
                 .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
    return { type:'scatter', mode:'lines', name:s,
             x: rows.map(r=>r.quarter_label),
             y: rows.map(r=>r.median_dwelling_price_aud/1000),
             line:{width:2.2, color:STATE_COLOR[s]} };
  });
  Plotly.react('prMedianTrend', tr2,
    {...PLOT_LAYOUT, yaxis:{...PLOT_LAYOUT.yaxis, title:"AUD '000"}}, CFG);
}

function renderYield(){
  const q = quarterFilter.value;
  const sel = stateFilter.value;
  const states = sel==='ALL' ? STATE_ORDER : [sel];
  const traces = states.map(s=>{
    const rows = DATA.rent.filter(r=>r.state_code===s)
                  .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
    return { type:'scatter', mode:'lines', name:s,
             x: rows.map(r=>r.quarter_label),
             y: rows.map(r=>r.gross_rental_yield_pct),
             line:{width:2.2, color:STATE_COLOR[s]} };
  });
  Plotly.react('yiTrend', traces,
    {...PLOT_LAYOUT, yaxis:{...PLOT_LAYOUT.yaxis, title:'Gross yield (%)'}}, CFG);

  const snap = filterStates(DATA.rent.filter(r=>r.quarter_label===q));
  Plotly.react('yiScatter',[{
    type:'scatter', mode:'markers+text',
    x: snap.map(r=>r.median_weekly_rent_aud),
    y: snap.map(r=>r.gross_rental_yield_pct),
    text: snap.map(r=>r.state_code), textposition:'top center',
    marker:{ size:26, color: snap.map(r=>STATE_COLOR[r.state_code]),
             line:{color:'#fff', width:2}, opacity:.95 },
    hovertemplate:'%{text}<br>Rent $%{x}/wk<br>Yield %{y:.2f}%<extra></extra>'
  }], {...PLOT_LAYOUT,
       xaxis:{...PLOT_LAYOUT.xaxis, title:'Median weekly rent (AUD)'},
       yaxis:{...PLOT_LAYOUT.yaxis, title:'Gross yield (%)'}}, CFG);

  const sorted = [...snap].sort((a,b)=>a.gross_rental_yield_pct-b.gross_rental_yield_pct);
  Plotly.react('yiBars',[{
    type:'bar', orientation:'h',
    x: sorted.map(r=>r.gross_rental_yield_pct),
    y: sorted.map(r=>r.state_code),
    marker:{color: sorted.map(r=>STATE_COLOR[r.state_code])},
    text: sorted.map(r=>r.gross_rental_yield_pct.toFixed(2)+'%'),
    textposition:'outside', cliponaxis:false,
    hovertemplate:'%{y}: %{x:.2f}%<extra></extra>'
  }], {...PLOT_LAYOUT, xaxis:{...PLOT_LAYOUT.xaxis, title:'Gross yield (%)'}}, CFG);
}

function renderAfford(){
  const q = quarterFilter.value;
  const sel = stateFilter.value;
  const states = sel==='ALL' ? STATE_ORDER : [sel];
  const traces = states.map(s=>{
    const rows = DATA.afford.filter(r=>r.state_code===s)
                  .sort((a,b)=>a.quarter_label.localeCompare(b.quarter_label));
    return { type:'scatter', mode:'lines', name:s,
             x: rows.map(r=>r.quarter_label),
             y: rows.map(r=>r.price_to_income_ratio),
             line:{width:2.2, color:STATE_COLOR[s]} };
  });
  // reference bands for affordability tiers
  const xs = [...new Set(DATA.afford.map(r=>r.quarter_label))].sort();
  const refLine = (val,color,name)=>({type:'scatter', mode:'lines', name,
     x:xs, y:xs.map(()=>val),
     line:{color, dash:'dash', width:1}, showlegend:false, hoverinfo:'skip'});
  traces.push(refLine(3,'#2E8B57','Affordable'));
  traces.push(refLine(5,'#E0A800','Seriously unaff.'));
  traces.push(refLine(7,'#C73E1D','Severely unaff.'));
  Plotly.react('afTrend', traces,
    {...PLOT_LAYOUT, yaxis:{...PLOT_LAYOUT.yaxis, title:'Price ÷ Annual Income (×)'}}, CFG);

  const snap = filterStates(DATA.afford.filter(r=>r.quarter_label===q));
  const sorted = [...snap].sort((a,b)=>a.price_to_income_ratio-b.price_to_income_ratio);
  Plotly.react('afBars',[{
    type:'bar', orientation:'h',
    x: sorted.map(r=>r.price_to_income_ratio),
    y: sorted.map(r=>r.state_code),
    marker:{color: sorted.map(r=>
      r.price_to_income_ratio<=4?'#2E8B57':
      r.price_to_income_ratio<=7?'#E0A800':'#C73E1D')},
    text: sorted.map(r=>r.price_to_income_ratio.toFixed(1)+'x'),
    textposition:'outside', cliponaxis:false,
    hovertemplate:'%{y}: %{x:.2f}x<extra></extra>'
  }], {...PLOT_LAYOUT, xaxis:{...PLOT_LAYOUT.xaxis, title:'Price-to-income (×)'}}, CFG);

  Plotly.react('afScatter',[{
    type:'scatter', mode:'markers+text',
    x: snap.map(r=>r.median_annual_household_income_aud/1000),
    y: snap.map(r=>r.median_dwelling_price_aud/1000),
    text: snap.map(r=>r.state_code+' ('+r.price_to_income_ratio.toFixed(1)+'x)'),
    textposition:'top center',
    marker:{ size:28, color: snap.map(r=>STATE_COLOR[r.state_code]),
             line:{color:'#fff', width:2} },
    hovertemplate:'%{text}<br>Income $%{x:.0f}K<br>Price $%{y:.0f}K<extra></extra>'
  },
  // Multiple guide lines
  ...[3,5,7].map((m,i)=>{
     const xs = [70,160];
     return { type:'scatter', mode:'lines',
       x:xs, y:xs.map(v=>v*m), name:m+'×',
       line:{color: ['#2E8B57','#E0A800','#C73E1D'][i], dash:'dash', width:1},
       showlegend:false, hoverinfo:'skip'};
  })],
  {...PLOT_LAYOUT,
   xaxis:{...PLOT_LAYOUT.xaxis, title:"Median annual income (AUD '000)"},
   yaxis:{...PLOT_LAYOUT.yaxis, title:"Median dwelling price (AUD '000)"}}, CFG);
}

function renderAll(){
  renderKPIs();
  renderOverview();
  renderPrices();
  renderYield();
  renderAfford();
}
renderAll();
</script>
</body>
</html>
"""
html = html.replace("__DATA__", json.dumps(payload, separators=(",",":")))
with open(f"{OUT}/index.html", "w") as f:
    f.write(html)
print(f"Wrote {OUT}/index.html ({len(html)/1024:.1f} KB)")
