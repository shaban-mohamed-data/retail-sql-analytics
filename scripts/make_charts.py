#!/usr/bin/env python3
"""Render every chart in charts/ from the query results in outputs/.
All figures come from the CSV files produced by scripts/run_queries.py."""
import csv, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

OUT = 'charts'
os.makedirs(OUT, exist_ok=True)

NAVY, BLUE, TEAL, AMBER, RED, GREY = '#12304f', '#2f7dd1', '#16a3a3', '#e0a33e', '#c0504d', '#8b97a6'
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#d3d9e0',
    'axes.labelcolor': '#3d4a59', 'text.color': '#1d2a38', 'xtick.color': '#5b6b7c',
    'ytick.color': '#5b6b7c', 'axes.titlesize': 12.5, 'axes.titleweight': 'bold',
    'figure.facecolor': 'white', 'axes.facecolor': 'white', 'savefig.dpi': 200,
})

def rows(name):
    with open(f'outputs/{name}.csv', newline='') as f:
        return list(csv.DictReader(f))

def save(fig, name):
    fig.tight_layout()
    fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('wrote', name)

def clean_axes(ax, grid='y'):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    if grid == 'y':
        ax.yaxis.grid(True, color='#e8ecf1', lw=0.9); ax.set_axisbelow(True)
    elif grid == 'x':
        ax.xaxis.grid(True, color='#e8ecf1', lw=0.9); ax.set_axisbelow(True)

def money_fmt(v, _=None):
    if v >= 1_000_000: return f'£{v/1e6:.1f}M'
    if v >= 1000: return f'£{v/1000:.0f}k'
    return f'£{v:.0f}'
money = FuncFormatter(money_fmt)

# 1. monthly revenue -------------------------------------------------------
r = rows('q01_monthly_revenue')
labels = [x['ym'] for x in r]; rev = [float(x['revenue']) for x in r]
fig, ax = plt.subplots(figsize=(9, 4.2))
cols = [AMBER if i == len(rev) - 1 else BLUE for i in range(len(rev))]
bars = ax.bar(range(len(rev)), rev, color=cols, width=0.72)
bars[-1].set_hatch('///'); bars[-1].set_edgecolor('white')
roll = [np.mean(rev[max(0, i-2):i+1]) for i in range(len(rev))]
ax.plot(range(len(rev)), roll, color=NAVY, lw=1.8, label='3-month rolling average')
ax.set_xticks(range(len(labels)))
ax.set_xticklabels([l if l.endswith(('-01', '-04', '-07', '-10')) else '' for l in labels], fontsize=9)
ax.yaxis.set_major_formatter(money); clean_axes(ax)
ax.set_ylim(0, max(rev)*1.30)
ax.set_title('Monthly revenue, Dec 2009 - Dec 2011')
ax.set_title('Monthly revenue, Dec 2009 - Dec 2011')
ax.legend(frameon=False, fontsize=9, loc='upper left')
save(fig, 'monthly_revenue')

# 2. RFM segments ----------------------------------------------------------
r = sorted(rows('q03_rfm'), key=lambda x: float(x['revenue_share_pct']))
names = [x['segment'] for x in r]
cshare = [float(x['customer_share_pct']) for x in r]
rshare = [float(x['revenue_share_pct']) for x in r]
y = np.arange(len(names)); h = 0.38
fig, ax = plt.subplots(figsize=(8.4, 4.0))
ax.barh(y + h/2, cshare, height=h, color=GREY, label='% of customers')
ax.barh(y - h/2, rshare, height=h, color=TEAL, label='% of revenue')
for i, (c, s) in enumerate(zip(cshare, rshare)):
    ax.text(c + 0.8, i + h/2, f'{c:.0f}%', va='center', fontsize=8.5, color='#5b6b7c')
    ax.text(s + 0.8, i - h/2, f'{s:.0f}%', va='center', fontsize=8.5, color=TEAL)
ax.set_yticks(y); ax.set_yticklabels(names, fontsize=9.5)
ax.set_xlabel('share (%)'); ax.set_xlim(0, 78); clean_axes(ax, 'x')
ax.set_title('RFM segments: 23% of customers carry 69% of revenue')
ax.legend(frameon=False, fontsize=9, loc='lower right')
save(fig, 'rfm_segments')

# 3. country share ---------------------------------------------------------
r = rows('q07_country_rank')[:10]
names = [x['country'] for x in r][::-1]
share = [float(x['revenue_share_pct']) for x in r][::-1]
fig, ax = plt.subplots(figsize=(8.4, 3.9))
bars = ax.barh(names, share, color=[TEAL if i == len(share)-1 else BLUE for i in range(len(share))], height=0.68)
for i, s in enumerate(share):
    ax.text(s + 0.9, i, f'{s:.2f}%', va='center', fontsize=8.5, color='#3d4a59')
ax.set_xlim(0, 96); ax.set_xlabel('share of revenue (%)'); clean_axes(ax, 'x')
ax.set_title('Revenue by country: the UK is 86% of the business')
save(fig, 'country_share')

# 4. weekday x hour heatmap ------------------------------------------------
r = rows('q08_hour_weekday')
days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
order = {'Mon':1,'Tue':2,'Wed':3,'Thu':4,'Fri':5,'Sat':6,'Sun':0}
grid = np.zeros((7, 24))
for x in r:
    grid[days.index(x['weekday']), int(x['hour'])] = float(x['revenue'])
fig, ax = plt.subplots(figsize=(9.2, 3.4))
im = ax.imshow(grid, aspect='auto', cmap='YlGnBu')
ax.set_yticks(range(7)); ax.set_yticklabels(days, fontsize=9)
ax.set_xticks(range(0, 24, 2)); ax.set_xticklabels([f'{h:02d}' for h in range(0, 24, 2)], fontsize=8.5)
ax.set_xlabel('hour of day (invoice timestamp)')
cb = fig.colorbar(im, ax=ax, pad=0.015); cb.ax.yaxis.set_major_formatter(money); cb.ax.tick_params(labelsize=8)
ax.set_title('Revenue by weekday and hour: a weekday, lunchtime business')
save(fig, 'heatmap_hour_weekday')

# 5. cohort retention ------------------------------------------------------
r = rows('q05_cohort_retention')
cohorts = sorted({x['cohort_month'] for x in r})
months = list(range(0, 13))
mat = np.full((len(cohorts), len(months)), np.nan)
size = {}
for x in r:
    mat[cohorts.index(x['cohort_month']), int(x['month_number'])] = float(x['retention_pct'])
    size[x['cohort_month']] = int(x['cohort_size'])
fig, ax = plt.subplots(figsize=(9.2, 5.6))
im = ax.imshow(mat, aspect='auto', cmap='Blues', vmin=0, vmax=60)
ax.set_xticks(months); ax.set_xticklabels([f'M{m}' for m in months], fontsize=8.5)
ax.set_yticks(range(len(cohorts)))
ax.set_yticklabels([f'{c}  (n={size[c]})' for c in cohorts], fontsize=7.6)
for i in range(len(cohorts)):
    for j in months:
        if not np.isnan(mat[i, j]):
            ax.text(j, i, f'{mat[i,j]:.0f}', ha='center', va='center', fontsize=6.6,
                    color='white' if mat[i, j] > 30 else '#2b3a4a')
ax.set_title('Cohort retention (% of a sign-up month still buying, M0-M12)')
ax.set_xlabel('months since first purchase')
cb = fig.colorbar(im, ax=ax, pad=0.012); cb.set_label('% active', fontsize=8.5); cb.ax.tick_params(labelsize=8)
save(fig, 'cohort_retention')

# 6. new vs returning ------------------------------------------------------
r = rows('q11_new_vs_returning')
labels = [x['ym'] for x in r]
new = [float(x['new_revenue']) for x in r]; ret = [float(x['returning_revenue']) for x in r]
fig, ax = plt.subplots(figsize=(9, 4.0))
ax.bar(range(len(labels)), new, color=AMBER, width=0.72, label='first-time customers')
ax.bar(range(len(labels)), ret, bottom=new, color=BLUE, width=0.72, label='returning customers')
ax.set_xticks(range(len(labels)))
ax.set_xticklabels([l if l.endswith(('-01', '-04', '-07', '-10')) else '' for l in labels], fontsize=9)
ax.yaxis.set_major_formatter(money); clean_axes(ax)
ax.set_ylim(0, max([n+r_ for n, r_ in zip(new, ret)])*1.22)
tot_new, tot_ret = sum(new), sum(ret)
ax.set_title(f'New vs returning revenue: {100*tot_ret/(tot_new+tot_ret):.0f}% comes from customers who already bought')
ax.legend(frameon=False, fontsize=9, loc='upper left', framealpha=0.95, bbox_to_anchor=(0.0, 1.0))
save(fig, 'new_vs_returning')

# 7. ABC curve -------------------------------------------------------------
r = rows('q06_product_abc')
cum = [float(x['cumulative_share_pct']) for x in r]
fig, ax = plt.subplots(figsize=(8.6, 4.0))
ax.plot(range(1, len(cum)+1), cum, color=NAVY, lw=1.6)
ax.axhline(80, color=AMBER, ls='--', lw=1.1); ax.axhline(95, color=TEAL, ls='--', lw=1.1)
n80 = next(i for i, c in enumerate(cum) if c >= 80) + 1
n95 = next(i for i, c in enumerate(cum) if c >= 95) + 1
ax.axvline(n80, color=AMBER, ls=':', lw=1.0); ax.axvline(n95, color=TEAL, ls=':', lw=1.0)
ax.text(n80+40, 55, f'A: {n80:,} products\n= 80% of revenue', fontsize=8.6, color='#8a5a12')
ax.text(n95+40, 30, f'B ends at {n95:,}', fontsize=8.6, color='#0f6f6f')
ax.set_xlim(0, len(cum)); ax.set_ylim(0, 101)
ax.set_xlabel('products, ranked by revenue'); ax.set_ylabel('cumulative share of revenue (%)')
ax.set_title(f'ABC curve: {n80:,} of {len(cum):,} products make 80% of the money')
clean_axes(ax, 'y')
save(fig, 'abc_curve')

# 8. basket value by size --------------------------------------------------
r = rows('q09_basket')
names = [x['basket_bucket'] for x in r]
vals = [float(x['avg_value']) for x in r]
shares = [float(x['order_share_pct']) for x in r]
fig, ax = plt.subplots(figsize=(8.2, 3.7))
bars = ax.bar(names, vals, color=BLUE, width=0.6)
for b, v, s in zip(bars, vals, shares):
    ax.text(b.get_x() + b.get_width()/2, v + 22, f'£{v:,.0f}\n{s:.0f}% of orders', ha='center', fontsize=8.4, color='#3d4a59')
ax.set_ylim(0, max(vals)*1.28); ax.yaxis.set_major_formatter(money)
ax.set_xlabel('distinct products on the invoice'); clean_axes(ax)
ax.set_title('Average order value by basket size')
save(fig, 'basket_value')

# 9. returns ---------------------------------------------------------------
r = rows('q12_returns')
labels = [x['ym'] for x in r]; rate = [float(x['return_rate_pct']) for x in r]
fig, ax = plt.subplots(figsize=(9, 3.4))
cols = [AMBER if l == '2011-12' else BLUE for l in labels]
ax.bar(range(len(labels)), rate, color=cols, width=0.7)
ax.set_xticks(range(len(labels)))
ax.set_xticklabels([l if l.endswith(('-01', '-04', '-07', '-10')) else '' for l in labels], fontsize=9)
ax.set_ylabel('returned value / gross sales (%)'); clean_axes(ax)
ax.set_title('Returns rate by month')
save(fig, 'returns_rate')
print('done')
