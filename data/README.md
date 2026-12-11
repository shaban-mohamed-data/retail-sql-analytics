# Data

`data/raw/` is not committed. Fetch and build it with:

```bash
python scripts/load_db.py --download
```

That downloads `online+retail+ii.zip` (45 MB) from the UCI Machine Learning Repository, converts
the workbook to `data/raw/online_retail_II.csv`, and builds `data/retail.db`.

Source: Online Retail II, UCI ML Repository dataset 502, CC BY 4.0.
<https://archive.ics.uci.edu/dataset/502/online+retail+ii>
