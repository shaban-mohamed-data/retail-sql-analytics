#!/usr/bin/env python3
"""Run every sql/q*.sql file against data/retail.db and save each result set
to outputs/<name>.csv. Also writes outputs/summary.json with the headline
numbers the README quotes, so the write-up cannot drift from the data."""
import csv, glob, json, os, sqlite3, time

DB = 'data/retail.db'
OUT = 'outputs'

def run():
    os.makedirs(OUT, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    summary = {'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'queries': {}}
    t_all = time.time()
    # data-quality checks first (view from sql/02_quality.sql)
    qrows = con.execute('SELECT check_name, value FROM v_quality').fetchall()
    with open(f'{OUT}/q00_data_quality.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['check_name', 'value']); w.writerows([list(r) for r in qrows])
    print(f"{'q00_data_quality':28s} {len(qrows):6d} rows")
    for path in sorted(glob.glob('sql/q*.sql')):
        name = os.path.splitext(os.path.basename(path))[0]
        sql = open(path).read()
        t0 = time.time()
        cur = con.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description]
        with open(f'{OUT}/{name}.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(cols); w.writerows([list(r) for r in rows])
        summary['queries'][name] = {'rows': len(rows), 'seconds': round(time.time() - t0, 3), 'columns': cols}
        print(f'{name:28s} {len(rows):6d} rows  {time.time()-t0:5.2f}s')
    q = lambda s: con.execute(s).fetchall()
    monthly = q("SELECT ym, revenue FROM (SELECT strftime('%Y-%m', invoice_ts) ym, SUM(line_revenue) revenue FROM v_sales GROUP BY 1) ORDER BY ym")
    peak = max(monthly, key=lambda r: r[1]); low = min(monthly, key=lambda r: r[1])
    total = sum(r[1] for r in monthly)
    cust = q("SELECT COUNT(DISTINCT customer_id) FROM v_sales WHERE customer_id <> ''")[0][0]
    orders = q("SELECT COUNT(DISTINCT invoice) FROM v_sales")[0][0]
    top20 = q("""WITH c AS (SELECT customer_id, SUM(line_revenue) rev FROM v_sales WHERE customer_id<>'' GROUP BY 1)
                 SELECT SUM(rev) FROM (SELECT rev FROM c ORDER BY rev DESC LIMIT 20)""")[0][0]
    summary['headline'] = {
        'raw_rows': q("SELECT COUNT(*) FROM raw_lines")[0][0],
        'clean_rows': q("SELECT COUNT(*) FROM v_sales")[0][0],
        'duplicate_rows_removed': q("""SELECT COALESCE(SUM(c-1),0) FROM (SELECT COUNT(*) c FROM raw_lines
              GROUP BY invoice, stock_code, quantity, invoice_ts, price, customer_id HAVING c>1)""")[0][0],
        'revenue_total': round(total, 2),
        'orders': orders,
        'customers': cust,
        'avg_order_value': round(total / orders, 2),
        'months': len(monthly),
        'first_month': monthly[0][0], 'last_month': monthly[-1][0],
        'peak_month': peak[0], 'peak_month_revenue': round(peak[1], 2),
        'lowest_month': low[0], 'lowest_month_revenue': round(low[1], 2),
        'top20_customer_share_pct': round(100 * top20 / total, 1),
        'countries': q("SELECT COUNT(DISTINCT country) FROM v_sales")[0][0],
        'products': q("SELECT COUNT(DISTINCT stock_code) FROM v_sales")[0][0],
    }
    summary['total_seconds'] = round(time.time() - t_all, 2)
    json.dump(summary, open(f'{OUT}/summary.json', 'w'), indent=2)
    print(json.dumps(summary['headline'], indent=2))
    print('all queries in', summary['total_seconds'], 's')

if __name__ == '__main__':
    run()
