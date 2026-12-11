#!/usr/bin/env python3
"""Build the analysis database from the raw UCI file.

Two modes:
  python scripts/load_db.py --from-csv data/raw/online_retail_II.csv
  python scripts/load_db.py --download        # fetch + convert from UCI (45 MB)

The UCI workbook is an .xlsx, so the converter streams its XML directly
(openpyxl takes minutes on 1.07M rows; this takes ~30s).
"""
import argparse, csv, os, sqlite3, sys, time, urllib.request, zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
EPOCH = datetime(1899, 12, 30)
UCI_URL = 'https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip'
DB = 'data/retail.db'

def col_idx(ref):
    s = ''.join(c for c in ref if c.isalpha()); n = 0
    for c in s: n = n * 26 + (ord(c) - 64)
    return n - 1

def convert(xlsx_path, out_csv):
    z = zipfile.ZipFile(xlsx_path)
    ss = []
    with z.open('xl/sharedStrings.xml') as f:
        for _, el in ET.iterparse(f, events=('end',)):
            if el.tag == NS + 'si':
                ss.append(''.join(t.text or '' for t in el.iter(NS + 't'))); el.clear()
    with open(out_csv, 'w', newline='', encoding='utf-8') as out:
        w = csv.writer(out)
        w.writerow(['sheet', 'invoice', 'stock_code', 'description', 'quantity',
                    'invoice_ts', 'price', 'customer_id', 'country'])
        for sheet, path in [('2009-2010', 'xl/worksheets/sheet1.xml'),
                            ('2010-2011', 'xl/worksheets/sheet2.xml')]:
            with z.open(path) as f:
                for _, el in ET.iterparse(f, events=('end',)):
                    if el.tag != NS + 'row':
                        continue
                    vals = {}
                    for c in el.iter(NS + 'c'):
                        t = c.get('t'); v = c.find(NS + 'v'); isn = c.find(NS + 'is')
                        if t == 's' and v is not None: val = ss[int(v.text)]
                        elif t == 'inlineStr' and isn is not None: val = ''.join(x.text or '' for x in isn.iter(NS + 't'))
                        elif v is not None: val = v.text
                        else: val = ''
                        vals[col_idx(c.get('r'))] = val
                    g = lambda i: vals.get(i, '')
                    if g(0) == 'Invoice':
                        el.clear(); continue
                    try: qty = int(float(g(3)))
                    except Exception: qty = g(3)
                    try: price = float(g(5))
                    except Exception: price = g(5)
                    try: ts = (EPOCH + timedelta(days=float(g(4)))).strftime('%Y-%m-%d %H:%M:%S')
                    except Exception: ts = g(4)
                    w.writerow([sheet, g(0), g(1), g(2), qty, ts, price, g(6), g(7)])
                    el.clear()

def build(csv_path, db_path=DB):
    if os.path.exists(db_path): os.remove(db_path)
    con = sqlite3.connect(db_path)
    con.executescript(open('sql/00_schema.sql').read())
    with open(csv_path, newline='', encoding='utf-8') as f:
        r = csv.reader(f); next(r)
        con.executemany('INSERT INTO raw_lines VALUES (?,?,?,?,?,?,?,?,?)', r)
    con.commit()
    con.executescript(open('sql/01_clean.sql').read())
    con.commit()
    for view_sql in ['02_quality.sql']:
        pass
    con.executescript(open('sql/02_quality.sql').read())
    con.commit()
    con.close()

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--download', action='store_true')
    ap.add_argument('--from-csv', default='data/raw/online_retail_II.csv')
    a = ap.parse_args()
    t0 = time.time()
    if a.download or not os.path.exists(a.from_csv):
        os.makedirs('data/raw', exist_ok=True)
        zp = 'data/raw/online_retail_ii.zip'
        if not os.path.exists(zp):
            print('downloading', UCI_URL, flush=True)
            urllib.request.urlretrieve(UCI_URL, zp)
        print('converting workbook ->', a.from_csv, flush=True)
        convert(zp, a.from_csv)
    print('building', DB, flush=True)
    build(a.from_csv)
    con = sqlite3.connect(DB)
    n = con.execute('SELECT COUNT(*) FROM raw_lines').fetchone()[0]
    print(f'loaded {n:,} raw lines in {time.time()-t0:.1f}s')
