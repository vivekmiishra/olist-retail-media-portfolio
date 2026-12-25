"""
Render "evidence" screenshots from executed notebooks: one PNG per assignment step,
showing the exact code cell(s) next to their saved outputs.

Usage (after running the notebooks so they contain outputs):
    pip install playwright pygments nbformat && playwright install chromium
    python tools/make_evidence.py            # writes PNGs to evidence/

Every image is produced from the notebook's own saved cells, so the code and
output in a screenshot are exactly what the notebook ran.
"""
import html
import os
import sys
import nbformat
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_DIR = os.path.join(ROOT, "notebooks")
OUT_DIR = os.path.join(ROOT, "evidence")
BARE = "--bare" in sys.argv   # no title/footer: for slides that carry their own title
if BARE:
    OUT_DIR = os.path.join(ROOT, "evidence", "bare")

# (file name, task label, step title, subtitle, notebook, [cell indices], layout)
# layout: "side" = code left, output right;  "stack" = code above output;
#         "cols" = like stack but long text output flows into two columns
STEPS = [
    # ---- Task 1A: SQL --------------------------------------------------------------
    ("1A-01_load", "Task 1A · SQL", "Schema load and row counts",
     "COPY each CSV into PostgreSQL, then count rows per table", "01_sql_postgresql.ipynb", [6], "side"),
    ("1A-02_rank_ntile", "Task 1A · SQL · Query 1", "Ranking window functions: RANK() and NTILE(4)",
     "Leading seller per category and revenue share of the top quartile", "01_sql_postgresql.ipynb", [8], "side"),
    ("1A-03_lag", "Task 1A · SQL · Query 2", "Comparison window function: LAG()",
     "Month-over-month revenue growth per category", "01_sql_postgresql.ipynb", [11], "side"),
    ("1A-04_cte", "Task 1A · SQL · Query 3", "Common table expressions (three chained CTEs)",
     "Category ad-readiness scorecard", "01_sql_postgresql.ipynb", [14], "side"),
    ("1A-05_correlated", "Task 1A · SQL · Query 4", "Correlated sub-query",
     "High-volume sellers with no sale in the last 90 days", "01_sql_postgresql.ipynb", [17], "side"),
    ("1A-06_explain_before", "Task 1A · SQL · Optimisation", "EXPLAIN ANALYZE before the index",
     "Sequential scans of order_items inside every correlated sub-plan", "01_sql_postgresql.ipynb", [20], "stack"),
    ("1A-07_explain_after", "Task 1A · SQL · Optimisation", "CREATE INDEX, then EXPLAIN ANALYZE again",
     "Bitmap Index Scan on idx_order_items_seller_id", "01_sql_postgresql.ipynb", [21, 22], "stack"),
    ("1A-08_explain_compare", "Task 1A · SQL · Optimisation", "Before vs after comparison",
     "Execution time and scan types parsed from both plans", "01_sql_postgresql.ipynb", [23], "side"),
    # ---- Task 1B: MongoDB -----------------------------------------------------------
    ("1B-01_sample_document", "Task 1B · MongoDB", "Sample document",
     "One order with embedded items, payments and review", "02_nosql_mongodb.ipynb", [8], "side"),
    ("1B-02_pipeline", "Task 1B · MongoDB", "Aggregation pipeline: $match, $unwind, $group, $project, $sort",
     "Top 10 categories by delivered revenue, Jan-Aug 2018", "02_nosql_mongodb.ipynb", [10], "side"),
    ("1B-03_index", "Task 1B · MongoDB", "Index supporting the pipeline",
     "Query plan without and with the compound index", "02_nosql_mongodb.ipynb", [12, 13], "stack"),
    # ---- Task 2: PySpark -----------------------------------------------------------
    ("2-01_session_load", "Task 2 · PySpark · Step 1", "SparkSession and CSV load (header, inferSchema)",
     "Six DataFrames loaded with row and column counts", "03_pyspark_processing.ipynb", [3, 5], "side"),
    ("2-02_schema", "Task 2 · PySpark · Step 1", "printSchema()",
     "Inferred types for orders and order_items", "03_pyspark_processing.ipynb", [7], "cols"),
    ("2-03_quality", "Task 2 · PySpark · Step 1", "Missing and invalid values",
     "Null counts per column and data-quality checks", "03_pyspark_processing.ipynb", [10, 11], "side"),
    ("2-04_clean", "Task 2 · PySpark · Step 1", "Cleaning and type correction",
     "Fill categories, cast zip codes, derive columns, deduplicate reviews", "03_pyspark_processing.ipynb", [13], "side"),
    ("2-05_select_filter", "Task 2 · PySpark · Step 1", "select and filter",
     "Late deliveries in 2018", "03_pyspark_processing.ipynb", [15], "stack"),
    ("2-06_groupby", "Task 2 · PySpark · Step 1", "groupBy with aggregation",
     "Orders by status and monthly delivered revenue", "03_pyspark_processing.ipynb", [16, 17], "side"),
    ("2-07_join", "Task 2 · PySpark · Step 2", "Join and unmatched records",
     "Left join of orders to order_items; orders with no items by status", "03_pyspark_processing.ipynb", [19], "side"),
    ("2-08_window", "Task 2 · PySpark · Step 2", "Window function: share of category revenue",
     "sum().over(partitionBy) and rank() per category", "03_pyspark_processing.ipynb", [22], "stack"),
    ("2-09_kpi_aov_ontime", "Task 2 · PySpark · Step 3", "KPIs 1-2: GMV/AOV and on-time delivery",
     "Calculated with Spark aggregations on delivered orders", "03_pyspark_processing.ipynb", [25, 27], "stack"),
    ("2-10_kpi_repeat_review", "Task 2 · PySpark · Step 3", "KPIs 3-4: repeat rate and review by delivery",
     "Repeat customers and satisfaction for late vs on-time orders", "03_pyspark_processing.ipynb", [29, 31], "stack"),
    ("2-11_text_load", "Task 2 · PySpark · Step 4", "Unstructured data: write and load a text file",
     "Review comments written as plain text, read back with spark.read.text", "03_pyspark_processing.ipynb", [34], "stack"),
    ("2-12_top_words", "Task 2 · PySpark · Step 4", "Top 10 words",
     "lower, split, explode, filter stop words, groupBy, count, orderBy", "03_pyspark_processing.ipynb", [35], "side"),
]

CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #F7F5F0; font-family: Inter, 'Segoe UI', Arial, sans-serif; color: #16202B; }
.card { width: 1760px; padding: 28px 32px 32px; }
.head { display: flex; align-items: baseline; gap: 18px; margin-bottom: 4px; }
.tag { font-size: 15px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #D9572B; }
.title { font-size: 26px; font-weight: 700; }
.sub { font-size: 16px; color: #4A5568; margin-bottom: 18px; }
.body { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 20px; align-items: start; }
.body.stack { display: flex; flex-direction: column; align-items: stretch; }
.pane { min-width: 0; display: flex; flex-direction: column; gap: 12px; }
.pane.o { max-width: 1000px; }
.side .code { white-space: pre-wrap; }
.code { background: #16202B; color: #E6EDF3; border-radius: 10px; padding: 30px 18px 14px; font: 14px/1.45 'DejaVu Sans Mono', Consolas, monospace; white-space: pre; overflow: hidden; position: relative; }
.code .lbl, .out .lbl { position: absolute; top: 6px; right: 12px; font: 600 11px Inter, Arial, sans-serif; letter-spacing: 1px; color: #8A99A8; }
.out { background: #FFFFFF; border: 1px solid #D6CFC2; border-radius: 10px; padding: 30px 18px 14px; position: relative; font: 13.5px/1.4 'DejaVu Sans Mono', Consolas, monospace; overflow: hidden; }
.out pre { margin: 0; white-space: pre; font: inherit; }
.cols pre { column-count: 2; column-gap: 28px; column-rule: 1px solid #ECE7DD; }
.out table { border-collapse: collapse; font: 13.5px/1.35 Inter, Arial, sans-serif; }
.out th, .out td { padding: 4px 10px; border-bottom: 1px solid #ECE7DD; text-align: right; }
.out th { border-bottom: 2px solid #16202B; font-weight: 600; }
.out thead th:first-child, .out tbody th { display: none; }
.out tbody td:nth-of-type(1), .out thead th:nth-of-type(2) { text-align: left; }
.foot { margin-top: 14px; font-size: 13px; color: #6B7280; }
.bare .head, .bare .sub, .bare .foot { display: none; }
.bare.card { padding: 0; background: transparent; }
body.b { background: transparent; }
"""

def code_html(src):
    fmt = HtmlFormatter(nowrap=True, style="monokai")
    return highlight(src, PythonLexer(), fmt)

def outputs_html(cell):
    parts = []
    for o in cell.get("outputs", []):
        if o.output_type == "stream":
            if o.get("name") == "stderr":
                continue
            parts.append(f"<pre>{html.escape(o.text.rstrip())}</pre>")
        elif o.output_type in ("execute_result", "display_data"):
            data = o.get("data", {})
            if "text/html" in data:
                parts.append(data["text/html"])
            elif "text/plain" in data:
                parts.append(f"<pre>{html.escape(data['text/plain'])}</pre>")
        elif o.output_type == "error":
            parts.append(f"<pre style='color:#B23A12'>{html.escape(o.ename + ': ' + o.evalue)}</pre>")
    return "\n".join(parts)

def build_page(tag, title, sub, nb, cells, layout, nb_name):
    fmt_css = HtmlFormatter(style="monokai").get_style_defs(".code")
    code_blocks, out_blocks = [], []
    for idx in cells:
        c = nb.cells[idx]
        n = c.get("execution_count") or ""
        code_blocks.append(f"<div class='code'><span class='lbl'>IN [{n}]</span>{code_html(c.source)}</div>")
        out = outputs_html(c)
        if out:
            out_blocks.append(f"<div class='out {'cols' if layout == 'cols' else ''}'><span class='lbl'>OUT [{n}]</span>{out}</div>")
    if not out_blocks:
        return None  # notebook not executed yet
    if layout == "side":
        body = (f"<div class='body side'><div class='pane'>{''.join(code_blocks)}</div>"
                f"<div class='pane o'>{''.join(out_blocks)}</div></div>")
    else:
        pairs = []
        for cb, ob in zip(code_blocks, out_blocks + [""] * (len(code_blocks) - len(out_blocks))):
            pairs.append(cb + ob)
        body = f"<div class='body stack'>{''.join(pairs)}</div>"
    return f"""<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{fmt_css}
.code span {{ background: transparent; }} .code {{ background: #16202B; }}</style></head>
<body class='{"b" if BARE else ""}'><div class='card {"bare" if BARE else ""}' id='card'>
<div class='head'><span class='tag'>{html.escape(tag)}</span><span class='title'>{html.escape(title)}</span></div>
<div class='sub'>{html.escape(sub)}</div>
{body}
<div class='foot'>Source: notebooks/{html.escape(nb_name)} · saved cell output</div>
</div></body></html>"""

def main(only=None):
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT_DIR, exist_ok=True)
    nbs = {}
    made, skipped = [], []
    launch = {}
    if os.path.exists("/usr/bin/google-chrome"):
        launch["executable_path"] = "/usr/bin/google-chrome"
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch)
        page = browser.new_page(viewport={"width": 1760, "height": 1000}, device_scale_factor=2)
        for name, tag, title, sub, nb_name, cells, layout in STEPS:
            if only and not name.startswith(only):
                continue
            nb = nbs.setdefault(nb_name, nbformat.read(os.path.join(NB_DIR, nb_name), 4))
            doc = build_page(tag, title, sub, nb, cells, layout, nb_name)
            if doc is None:
                skipped.append(name)
                continue
            page.set_content(doc)
            page.locator("#card").screenshot(path=os.path.join(OUT_DIR, f"{name}.png"), omit_background=BARE)
            made.append(name)
        browser.close()
    print(f"made {len(made)} screenshots in evidence/")
    if skipped:
        print("skipped (notebook has no saved outputs yet):", ", ".join(skipped))

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else None)
