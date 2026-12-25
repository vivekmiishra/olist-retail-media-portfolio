# Retail Media Analytics on the Olist Marketplace: Big Data Capstone Portfolio

**Module:** Big Data & Cloud-based AI Systems, Masters in Artificial Intelligence & Applied Data Science

## Purpose

This portfolio treats the Olist Brazilian e-commerce marketplace as a **retail media network (RMN)**: a retailer that sells on-site advertising, such as sponsored listings, to the sellers and brands on its platform. The same data is analysed with three technologies, each answering questions an RMN's ad-sales and ad-operations teams would ask:

| Task | Technology | What it shows |
|---|---|---|
| 1A | PostgreSQL | Seller rankings, category demand trends, ad-readiness scorecard, lapsed-seller detection, index optimisation |
| 1B | MongoDB | Order document design, category revenue aggregation, supporting index, NoSQL design brief |
| 2 | PySpark | Cleaning, joins, seller share of category revenue, four business KPIs, review-text word count, ETL/ELT justification |
| 3 | Written brief | Big data architecture for a GCC retail media network (separate document) |

## Repository structure

```
olist-retail-media-portfolio/
├── README.md
├── AI_Declaration.pdf          # how AI tools were used
├── docker-compose.yml          # PostgreSQL 16, MongoDB 7, Jupyter + Spark 3.5
├── .env.example                # copy to .env and set your own passwords
├── requirements.txt            # extra Python packages installed in the Jupyter container
├── data/                       # place the Olist CSV files here (not included)
├── notebooks/
│   ├── 01_sql_postgresql.ipynb
│   ├── 02_nosql_mongodb.ipynb
│   └── 03_pyspark_processing.ipynb
├── docs/
│   ├── nosql_design_brief.md   # same text as section 6 of notebook 02
│   ├── nosql_design_brief.pdf  # Task 1B brief as PDF
│   └── architecture_brief.pdf  # Task 3
├── presentation/               # final presentation slides (PDF)
├── evidence/                   # one PNG per required step: code cell + saved output
└── tools/make_evidence.py      # regenerates evidence/ from the executed notebooks
```

## Environment and setup

The saved outputs in the notebooks were produced in **Google Colab** (Option B). The Docker setup (Option A) runs the same notebooks unchanged with PostgreSQL, MongoDB and Spark in containers, so the full stack can be reproduced on any machine with one command. Either option gives the same results; only the query timings depend on the machine.

### Option A: Docker (full containerised stack)

Requires Docker Desktop (or Docker Engine with Compose v2) and about 4 GB of free memory.

1. Download the dataset (see *Data source* below) and copy the nine CSV files into `data/`.
2. Create your environment file and set your own values:
   ```bash
   cp .env.example .env
   ```
3. Start the services:
   ```bash
   docker compose up -d
   docker compose ps          # postgres and mongo should show "healthy"
   ```
4. Open Jupyter at <http://localhost:8888> and enter the `JUPYTER_TOKEN` value from `.env`. The notebooks are in `work/notebooks/`.
5. While a Spark job runs, the Spark UI is at <http://localhost:4040>.
6. Stop everything with `docker compose down`. Add `-v` to delete the database volumes as well.

The Jupyter container receives every connection setting (host, user, password, Mongo URI, data path) as an environment variable from `.env`. No credentials appear in the notebooks.

### Option B: Google Colab (no installation)

This is how the saved outputs in the notebooks were produced.

1. Create a folder called `olist` in **My Drive** and upload the Olist CSV files to it (the geolocation file is not needed).
2. In Colab, choose **File → Upload notebook** and open one of the notebooks from `notebooks/`.
3. Choose **Runtime → Run all** and allow Google Drive access when asked.

The first code cell of each notebook detects Colab and sets it up automatically: it mounts Drive, installs PostgreSQL 16 (notebook 1), MongoDB 7 (notebook 2) or PySpark 3.5.3 (notebook 3), and sets the connection variables. Notebook 1 asks for a database password in a hidden prompt, so no password is saved in the notebook. Outside Colab this cell does nothing. A Colab session is temporary, so the databases are rebuilt on every run.

### Option C: Local installation

Python 3.10+, Java 17 or newer, PostgreSQL 16 and MongoDB 7 running locally.

```bash
pip install pyspark==3.5.3 psycopg2-binary pymongo pandas jupyter
export PG_HOST=localhost PG_DATABASE=olist PG_USER=retail PG_PASSWORD=<your password>
export MONGO_URI="mongodb://localhost:27017/"
export DATA_DIR=../data
jupyter notebook
```

## Execution order

Run each notebook top to bottom with **Kernel → Restart & Run All** (Jupyter) or **Runtime → Run all** (Colab).

| Order | Notebook | Run time (approx.) | Notes |
|---|---|---|---|
| 1 | `01_sql_postgresql.ipynb` | 2-3 min | Creates the schema and loads all CSVs into PostgreSQL. The "before index" plan takes 15-30 s by design (44 s in Colab). |
| 2 | `02_nosql_mongodb.ipynb` | 1 min | Builds and inserts about 99k order documents into `olist_rmn.orders`. |
| 3 | `03_pyspark_processing.ipynb` | 2-4 min | Reads the CSVs directly. Writes `review_comments_txt/` into the data folder for the word count. |

Each notebook is independent and safe to re-run: tables, collections and indexes are dropped and recreated.

## Data source

**Olist Brazilian E-Commerce Public Dataset**, published by Olist on Kaggle: <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce> (licence CC BY-NC-SA 4.0). It contains real, anonymised marketplace orders from September 2016 to October 2018. Data after August 2018 is very sparse (about 20 orders).

| File | Rows | Used in |
|---|---|---|
| olist_orders_dataset.csv | 99,441 | 1A, 1B, 2 |
| olist_order_items_dataset.csv | 112,650 | 1A, 1B, 2 |
| olist_products_dataset.csv | 32,951 | 1A, 1B, 2 |
| olist_customers_dataset.csv | 99,441 | 1A, 1B, 2 |
| olist_sellers_dataset.csv | 3,095 | 1A |
| olist_order_payments_dataset.csv | 103,886 | 1A, 1B |
| olist_order_reviews_dataset.csv | 99,224 | 1A, 1B, 2 |
| product_category_name_translation.csv | 71 | 1A, 1B, 2 |
| olist_geolocation_dataset.csv | 1,000,163 | not used |

## Expected outputs

**01_sql_postgresql.ipynb**
- Row counts for 8 loaded tables
- Query 1 (`RANK`, `NTILE`): the top 10 categories; the top quartile of sellers holds 84-94% of revenue in each
- Query 2 (`LAG`): month-over-month revenue for three categories, with a Black Friday 2017 spike of +92% in health & beauty
- Query 3 (CTEs): ad-readiness scorecard for 22 categories (Promote / Monitor / Fix first)
- Query 4 (correlated sub-query): 58 lapsed high-volume sellers
- `EXPLAIN ANALYZE` before and after `idx_order_items_seller_id`: 44.2 s down to 1.54 s (28.6x faster, measured in Google Colab)

**02_nosql_mongodb.ipynb**
- One sample order document with embedded items, payments and review
- Aggregation: the top 10 categories by 2018 delivered revenue (health & beauty first)
- Plan changes from `COLLSCAN` to `IXSCAN` after creating the `status_purchase_ts` index; documents examined fall from 99,441 to 52,783
- NoSQL design brief (377 words)

**03_pyspark_processing.ipynb**
- Schemas, a data-quality check table and cleaning results
- Left join: 775 orders with no items, explained by status
- Window function: seller share of category revenue
- KPIs: AOV R$137.04, on-time delivery 91.9%, repeat customer rate 3.12%, average review 4.29 on time vs 2.57 late
- Top 10 review words (Portuguese, with English translations)
- ETL/ELT and Spark justification (about 250 words)

## Evidence screenshots

`evidence/` holds one image per assignment step (for example `1A-02_rank_ntile.png`, `2-08_window.png`). Each shows the notebook's code cell next to its saved output. They are generated from the notebooks themselves, so nothing is retyped:

```bash
pip install playwright pygments nbformat && playwright install chromium
python tools/make_evidence.py
```


## Limitations

- The dataset has no advertising data (impressions, clicks, spend), so ad metrics such as ROAS are discussed rather than calculated. A real RMN would join ad-server logs to these sales tables.
- Everything runs on a single machine (`local[*]` Spark, one Postgres and one Mongo instance). The code is cluster-ready, but scaling was not tested.
- Review text is Portuguese and uses a hand-written stop-word list. A proper NLP library would handle stemming (for example "entrega" and "entregue").

## AI-use declaration

Claude (Anthropic), an AI assistant, assisted with code, drafting and environment setup. The full declaration, with what was AI-assisted and what is my own work, is in `AI_Declaration.pdf`.
