# Online Retail II: revenue, customers and returns in SQL

Thirteen SQL queries against two years of real wholesale transactions, in SQLite, with
every result written to CSV and every chart rebuilt from those CSVs.

The data is **Online Retail II** from the UCI Machine Learning Repository: 1,067,371 invoice
lines from a UK online giftware wholesaler, 1 Dec 2009 to 9 Dec 2011. I loaded it into SQLite,
cleaned it with documented rules, and answered the questions a commercial analyst actually gets
asked, using joins, conditional aggregation, cohort analysis and window functions.

![Dashboard](dashboard/preview.png)

Open `dashboard/index.html` in any browser. It is one file with the charts embedded, so it works
offline, with no server and no CDN.

## Headline numbers

| Metric | Value |
|---|---|
| Raw invoice lines | 1,067,371 |
| Lines used for sales analysis | 1,036,877 |
| Revenue, 25 months | £20,108,995 |
| Orders (invoices) | 39,516 |
| Customers with an ID | 5,852 |
| Average order value | £508.88 |
| Products sold | 4,878 |
| Countries | 43 |
| Peak month | Nov 2011, £1,457,742 |
| Quietest month | Feb 2011, £508,870 |
| Revenue from the top 20 customers | 19.0% |
| Like-for-like growth, Jan-Nov 2011 vs 2010 | +2.9% (£8,877,679 vs £8,627,811) |

Average order value is high because this is a wholesaler: the median order carries 17 distinct
products and the biggest customers place 145 orders each over two years.

## What the data says

**Revenue is seasonal and Q4-heavy.** November 2011 was the best month at £1.46M, roughly 2.9x
February 2011 (£509k). Like-for-like (Jan-Nov, which avoids the truncated final month) the
business grew 2.9% year on year: flat, not booming.

**A fifth of the customers carry most of the money.** RFM quintiles put 1,340 customers (22.9%)
in the Champions segment, and they account for 69.0% of revenue. The 1,523 Hibernating customers
are 26.0% of the base and 3.1% of revenue. The top 20 customers alone are 19.0% of revenue; the
largest is customer 18102 with £608,822 across 145 orders.

**Retention is a first-order problem.** Of 24 cohorts with a month-1 reading, month-1 retention
averages 21%. The Dec 2009 cohort is the exception and the good news: 35% came back in month 1,
and 37.6% were still buying 12 months later. 1,618 customers (27.6%) bought exactly once.

**It is a weekday, lunchtime business.** Thursday is the biggest day (£4.12M), then Tuesday
(£3.97M). Saturday is £9,803, 0.05% of revenue: the warehouse and phone lines are shut. Orders
peak at 12:00 (6,369 orders), and the 10:00-15:00 window carries the day. Any campaign or
staffing plan that ignores this is planning for the wrong hours.

**A small catalogue does the work.** 1,035 of 4,878 products (21%) make 80% of revenue; the
bottom 2,564 make 5%. The best seller is 22423 REGENCY CAKESTAND 3 TIER at £344,563 across
3,918 orders.

**Basket size drives value.** Orders of 50+ distinct products are 10.0% of orders but average
£1,372 against £257 for single-item orders.

**Repeat buying is slow.** Median gap between a customer's consecutive orders is 25 days
(p25 = 7, p75 = 62, p90 = 136). That is the number a re-engagement email should be timed
against, not a weekly newsletter.

**Returns are small except in the truncated month.** 7,405 cancellation invoices returned
£726,519, 3.5% of gross. Monthly return rate sits at 1-4%; December 2011 reads 28% only
because nine selling days are in the file while the returns for the previous weeks land in them.

## The 13 queries

| File | Technique | Question |
|---|---|---|
| `q01_monthly_revenue.sql` | `LAG()` twice | Revenue, orders, AOV per month with MoM and YoY growth |
| `q02_running_total.sql` | `SUM() OVER (ORDER BY)` | Cumulative revenue and each month's share of the total |
| `q03_rfm.sql` | `NTILE(5)`, `CASE` | RFM quintiles and named segments, with revenue per segment |
| `q04_customer_pareto.sql` | `RANK()`, running `SUM()` | Top 20 customers and their cumulative share of revenue |
| `q05_cohort_retention.sql` | `MIN()` window, self-join | Acquisition cohorts and retention for M0-M12 |
| `q06_product_abc.sql` | Running `SUM()` | ABC classification of the catalogue by revenue |
| `q07_country_rank.sql` | `DENSE_RANK()` | Country league table with share of revenue |
| `q08_hour_weekday.sql` | `strftime`, conditional aggregation | Revenue and orders by weekday and hour |
| `q09_basket.sql` | `COUNT(DISTINCT)` per invoice | Basket size distribution and average value |
| `q10_repeat_gap.sql` | `LAG() PARTITION BY`, `ROW_NUMBER()` | Days between a customer's consecutive orders, p25-p90 |
| `q11_new_vs_returning.sql` | `MIN()` window, join | New vs returning revenue per month |
| `q12_returns.sql` | `LEFT JOIN`, `COALESCE` | Cancelled value against gross sales per month |
| `q13_affinity.sql` | Self-join on invoice | Product pairs that appear on the same invoice most often |

Each one is a plain `.sql` file you can paste into any SQLite client. `scripts/run_queries.py`
runs all of them and writes `outputs/<query>.csv` plus `outputs/summary.json`.

Top co-purchased pair: 22386 JUMBO BAG PINK WITH WHITE SPOTS and 85099B RED RETROSPOT JUMBO BAG,
on 1,426 invoices together.

## Data quality note

The raw file has real problems, and each one changes a number if you ignore it. `sql/02_quality.sql`
counts them; the counts are shown on the dashboard.

| Issue | Rows | Decision |
|---|---|---|
| Exact duplicate lines | 34,337 (£432,269, 2.1% of revenue) | **Kept.** In this file a repeat line is a second scan of the same product on the same invoice, not a load error. Removing them understates sales. |
| Missing customer ID | 243,007 (22.8%) | Kept in revenue totals, excluded from every customer-level query (RFM, cohorts, Pareto). |
| Cancellation invoices (`C...`) | 19,494 lines, £726,519 | Excluded from sales; analysed separately as returns. |
| Non-product service codes (`POST`, `DOT`, `M`, `BANK CHARGES`) | 6,093 | Excluded. They are postage and fees, not merchandise. |
| Zero or negative price | 6,207 | Excluded from revenue. Mostly stock adjustments and freebies. |
| Zero or negative quantity | 22,950 | Excluded from sales; negative quantities without a `C` invoice are damage/adjustment entries. |
| Missing description | 4,382 | Kept; the stock code still identifies the product. |
| Truncated final month | Dec 2011 has 8 selling days | Flagged in every chart and excluded from the like-for-like comparison. |

Two structural facts worth knowing before quoting anything: the file is a **wholesaler's** order
book, so order values are in the hundreds of pounds, not the tens; and the customer ID is missing
for a quarter of lines, which is why customer-level percentages are stated over 5,852 identified
customers, not over all revenue.

## How to run it

```bash
pip install -r requirements.txt      # pandas, matplotlib (numpy comes with them)

python scripts/load_db.py --download # fetch the 45 MB workbook, convert, load SQLite (about 4s after download)
python scripts/run_queries.py        # run the 13 queries, write outputs/*.csv + summary.json (about 50s)
python scripts/make_charts.py        # rebuild charts/*.png (about 4s)
python scripts/build_dashboard.py    # rebuild dashboard/index.html (self-contained)
```

`scripts/load_db.py` streams the workbook XML directly instead of using openpyxl, because
openpyxl takes minutes on 1.07M rows; this takes about 30 seconds for the conversion and 3.7
seconds for the SQLite load. Everything after that is plain SQL.

Measured on the machine that built this repo: load 3.7s, all 13 queries 49.3s (the self-join in
`q13` is 35.5s of that), charts 4.2s, dashboard build under a second.

## Files

```
sql/            00_schema.sql, 01_clean.sql (cleaning rules), 02_quality.sql, q01-q13
scripts/        load_db.py, run_queries.py, make_charts.py, build_dashboard.py
outputs/        one CSV per query + summary.json (the numbers this README quotes)
charts/         the nine PNG charts used on the dashboard
dashboard/      index.html (offline, self-contained) and preview.png
data/raw/       the downloaded workbook (not committed: 45 MB, fetched by load_db.py)
```

## Dataset and licence

- Dataset: **Online Retail II**, UCI Machine Learning Repository, dataset 502.
  <https://archive.ics.uci.edu/dataset/502/online+retail+ii>
- Donor: Daqing Chen, London South Bank University. Licence: **CC BY 4.0**.
- The code in this repository is MIT licensed (see `LICENSE`). The data stays under CC BY 4.0
  and is not redistributed here.

## What I would do next

- Turn the RFM segments into a scoring query that runs monthly, so segment movement is tracked
  rather than recomputed from scratch.
- Test whether the Nov peak is promotion-driven or calendar-driven by splitting the month into
  weeks; the data has no promotion flag, so this needs an outside calendar.
- Add a stock-keeping view: products in class C with high order counts are candidates for
  delisting, but the file has no margin data, so that decision needs cost prices.
