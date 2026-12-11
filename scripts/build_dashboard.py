#!/usr/bin/env python3
"""Build dashboard/index.html: one self-contained page (charts embedded as
base64, no CDN, no fonts, no network) from outputs/ and charts/."""
import base64, json, os, time

S = json.load(open('outputs/summary.json'))
H = S['headline']

def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()

CHARTS = [
    ('monthly_revenue', 'Revenue by month',
     f"Peak month {H['peak_month']} at £{H['peak_month_revenue']:,.0f}. The last bar is 9 days, not a collapse: the file ends 9 Dec 2011."),
    ('rfm_segments', 'Who the money comes from',
     "RFM quintiles over 5,852 customers. Champions are 23% of customers and 69% of revenue; hibernating customers are 26% of the base and 3% of revenue."),
    ('new_vs_returning', 'Acquisition or repeat business',
     "83% of all revenue comes from customers who had already bought before. New-customer revenue is spikiest in Q4 (Nov 2010, Nov 2011)."),
    ('cohort_retention', 'Do customers come back',
     "Each row is a sign-up month, each cell the % who bought again that many months later. Month-1 retention averages 21% across 24 cohorts; the Dec 2009 cohort holds 38% a year later."),
    ('country_share', 'Where the customers are',
     "The UK is 86% of revenue. EIRE, Netherlands and Germany are the only markets above 1.5%."),
    ('heatmap_hour_weekday', 'When orders happen',
     "Orders concentrate 10:00-15:00 on weekdays, peaking at 12:00. Saturday is near zero: this is a wholesale business that does not trade at the weekend."),
    ('abc_curve', 'Which products matter',
     "1,035 of 4,878 products (21%) make 80% of revenue. The bottom 2,564 products make 5%."),
    ('returns_rate', 'Returns',
     "Cancellations run at 1-4% of gross sales. The 28% reading in Dec 2011 is the partial month again: the returns land early, the sales do not."),
    ('basket_value', 'Basket size',
     "Average order value rises with basket size, from £257 for single-item orders to £1,372 for orders of 50+ products."),
]

KPIS = [
    ('£{:,.0f}'.format(H['revenue_total']), 'revenue, 25 months'),
    ('{:,}'.format(H['orders']), 'orders (invoices)'),
    ('{:,}'.format(H['customers']), 'customers with an ID'),
    ('£{:,.2f}'.format(H['avg_order_value']), 'average order value'),
    ('{:,}'.format(H['products']), 'products sold'),
    ('{:,.0f}%'.format(H['top20_customer_share_pct']), 'revenue from top 20 customers'),
]

import csv as _csv
_q = list(_csv.DictReader(open('outputs/q00_data_quality.csv')))
qrows = ''.join(f"<tr><td>{r['check_name']}</td><td class='num'>{int(r['value']):,}</td></tr>" for r in _q)

rows = ''.join(
    f"<tr><td class='q'>{name}</td><td>{v['rows']:,}</td><td>{v['seconds']:.2f}s</td></tr>"
    for name, v in S['queries'].items())

cards = ''.join(f"""
    <figure class="card">
      <img src="data:image/png;base64,{b64('charts/' + key + '.png')}" alt="{title}">
      <figcaption><b>{title}.</b> {cap}</figcaption>
    </figure>""" for key, title, cap in CHARTS)

kpi_html = ''.join(f"<div class='kpi'><div class='kpi-v'>{v}</div><div class='kpi-l'>{l}</div></div>" for v, l in KPIS)

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Online Retail II - Revenue &amp; Customer Analytics</title>
<style>
  :root {{ --navy:#12304f; --blue:#2f7dd1; --teal:#16a3a3; --amber:#e0a33e; --ink:#1d2a38; --muted:#5b6b7c; --line:#e3e8ee; --bg:#f6f8fa; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
         line-height:1.5; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:44px 28px 60px; }}
  header {{ border-bottom:3px solid var(--navy); padding-bottom:22px; margin-bottom:26px; }}
  .eyebrow {{ text-transform:uppercase; letter-spacing:.14em; font-size:11.5px; color:var(--blue); font-weight:700; }}
  h1 {{ font-size:32px; line-height:1.18; margin:8px 0 10px; letter-spacing:-.02em; }}
  .sub {{ color:var(--muted); font-size:15px; max-width:820px; }}
  .tags {{ margin-top:16px; display:flex; gap:8px; flex-wrap:wrap; }}
  .tag {{ background:#fff; border:1px solid var(--line); color:#3d4a59; font-size:12px; padding:5px 11px; border-radius:999px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(6, 1fr); gap:12px; margin:26px 0 34px; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:14px 14px 12px; }}
  .kpi-v {{ font-size:20px; font-weight:700; color:var(--navy); letter-spacing:-.02em; }}
  .kpi-l {{ font-size:11.5px; color:var(--muted); margin-top:3px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
  .card {{ margin:0; background:#fff; border:1px solid var(--line); border-radius:12px; padding:14px 14px 6px; }}
  .card img {{ width:100%; display:block; border-radius:6px; }}
  figcaption {{ font-size:12.8px; color:var(--muted); padding:10px 4px 8px; }}
  figcaption b {{ color:var(--ink); }}
  h2 {{ font-size:15px; text-transform:uppercase; letter-spacing:.1em; color:var(--navy); margin:40px 0 14px; }}
  .wide {{ grid-column:1 / -1; }}
  table {{ width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:10px; overflow:hidden; font-size:13px; }}
  th, td {{ text-align:left; padding:8px 12px; border-bottom:1px solid var(--line); }}
  th {{ background:#f0f4f8; font-size:11.5px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); }}
  td.q {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size:12px; }}
  tr:last-child td {{ border-bottom:none; }}
  footer {{ margin-top:38px; padding-top:18px; border-top:1px solid var(--line); color:var(--muted); font-size:12.5px; }}
  code {{ background:#eef2f6; padding:1px 5px; border-radius:4px; font-size:12px; }}
  .two {{ display:grid; grid-template-columns:1fr 1.25fr; gap:18px; align-items:start; }}
  table.quality td.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .note {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:6px 18px 12px; font-size:13px; color:#3d4a59; }}
  .note p {{ margin:10px 0; }}
  @media (max-width:900px) {{ .two {{ grid-template-columns:1fr; }} }}
  @media (max-width:900px) {{ .kpis {{ grid-template-columns:repeat(3,1fr); }} .grid {{ grid-template-columns:1fr; }} }}
</style></head>
<body><div class="wrap">
  <header>
    <div class="eyebrow">SQL portfolio project</div>
    <h1>Online Retail II: revenue, customers and returns in SQL</h1>
    <p class="sub">Two years of transactions from a UK online giftware wholesaler, loaded into SQLite and answered with
    13 SQL queries: joins, conditional aggregation, cohort retention, RFM quintiles and window functions.
    Every number on this page is produced by <code>scripts/run_queries.py</code> from the raw file.</p>
    <div class="tags">
      <span class="tag">1,067,371 raw lines</span>
      <span class="tag">25 months</span>
      <span class="tag">SQLite + window functions</span>
      <span class="tag">Python loader and charts</span>
      <span class="tag">offline, single HTML file</span>
    </div>
  </header>

  <div class="kpis">{kpi_html}</div>

  <div class="grid">{cards}</div>

  <h2>Data quality checks</h2>
  <div class="two">
    <table class="quality">
      <thead><tr><th>Check</th><th>Rows</th></tr></thead>
      <tbody>{qrows}</tbody>
    </table>
    <div class="note">
      <p><b>What was removed and what was kept.</b> Cancellation invoices (19,494 lines), non-product service
      codes such as POST and BANK CHARGES (6,093), and lines with a zero or negative price (6,207) or quantity
      (22,950) are excluded from sales analysis. They are counted above, not deleted from the source table.</p>
      <p><b>Kept on purpose:</b> 34,337 exact duplicate lines worth £432,269 (2.1% of revenue). In this file a
      duplicated line is a second scan of the same product on the same invoice, not a load error: removing them
      would understate sales. 243,007 lines (23%) have no customer ID; they stay in revenue totals but are
      excluded from every customer-level query.</p>
      <p><b>Partial periods:</b> the file ends 9 Dec 2011, so December 2011 is 9 days, not a collapse in demand.
      December 2009 is a full month. Both are flagged wherever they appear.</p>
    </div>
  </div>

  <h2>Queries in this project</h2>
  <table>
    <thead><tr><th>SQL file</th><th>Rows returned</th><th>Runtime</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>

  <footer>
    Data: <b>Online Retail II</b>, UCI Machine Learning Repository (dataset 502), donated by Daqing Chen, London South Bank University.
    Licence: CC BY 4.0. <br>
    Cleaning: product lines only, cancellations and non-product service codes removed, 34,337 exact duplicate lines kept and documented.
    Full rules and data-quality numbers in <code>README.md</code>.<br>
    Generated {S['generated_at']} by <code>scripts/build_dashboard.py</code>. No network requests: all charts are embedded in this file.
  </footer>
</div></body></html>"""

os.makedirs('dashboard', exist_ok=True)
open('dashboard/index.html', 'w', encoding='utf-8').write(html)
print('wrote dashboard/index.html', round(os.path.getsize('dashboard/index.html')/1024), 'KB')
