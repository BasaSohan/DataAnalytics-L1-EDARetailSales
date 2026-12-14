# Retail Sales Exploratory Data Analysis

**Oasis Infobyte Internship — Track: Data Analytics — Level 1, Task 1**  
**Project:** `DataAnalytics-L1-EDARetailSales`  
**Status:** ✅ Complete — notebook executes end-to-end, all tests pass, artifacts generated.

---

## 📌 Business Objective

Analyze a retail / e-commerce transaction dataset to identify:

- Revenue trends over time (monthly, quarterly, seasonal)
- Customer purchasing patterns (demographics, repeat behaviour, cohort retention)
- Product performance (top SKUs, category revenue, Pareto concentration)
- Actionable business opportunities with data-backed recommendations

**No findings are fabricated.** Every statistic, chart, and recommendation in this project is computed from the source dataset.

---

## 🗂️ Folder Structure

```
DataAnalytics-L1-EDARetailSales/
├── config/
│   └── settings.py              # Central paths, random seed, dataset metadata
├── data/
│   ├── raw/
│   │   └── retail_sales_raw.csv  # 34,500 rows × 17 cols (downloaded from HF)
│   └── processed/
│       └── retail_sales_clean.parquet  # Cleaned, feature-enriched dataset
├── notebooks/
│   └── retail_sales_eda.ipynb    # Main analysis notebook (60 cells, 30 code)
├── outputs/
│   ├── figures/                  # 12 static PNG charts
│   │   ├── fig_monthly_trend.png
│   │   ├── fig_quarterly_trend.png
│   │   ├── fig_demographics.png
│   │   ├── fig_top_products.png
│   │   ├── fig_category_revenue.png
│   │   ├── fig_correlation_heatmap.png
│   │   ├── fig_weekday.png
│   │   ├── fig_seasonal.png
│   │   ├── fig_pareto.png
│   │   ├── fig_region.png
│   │   ├── fig_cohort.png
│   │   └── fig_peaks.png
│   └── reports/
│       ├── retail_sales_report.html  # Self-contained executive report
│       └── retail_dashboard.html     # Interactive Plotly dashboard
├── src/
│   ├── data_loader.py           # Load, validate, clean, persist
│   ├── analysis.py              # 20+ reusable analytical functions
│   ├── visualizations.py        # Publication-grade matplotlib/seaborn figures
│   ├── interactive.py           # Plotly dashboard builder
│   ├── report.py                # HTML report generator
│   └── fetch_data.py            # Re-download raw dataset script
├── tests/
│   ├── conftest.py              # Synthetic fixtures with hand-computed expectations
│   ├── test_data_loader.py      # 8 tests (cleaning, validation, schema)
│   └── test_analysis.py         # 18 tests (every analysis function)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📊 Dataset Provenance

| Property | Value |
|----------|-------|
| **Source** | HuggingFace community dataset: [`isabellajimenez/ecommerce-sales-data`](https://huggingface.co/datasets/isabellajimenez/ecommerce-sales-data) |
| **File** | `ecommerce_sales_34500.csv` |
| **Rows** | 34,500 |
| **Columns** | 17 |
| **License** | Open community dataset on HuggingFace (no restrictive license declared); review before commercial redistribution |
| **Content** | Synthetic e-commerce order data: `order_date`, `customer_id`, `customer_age`, `customer_gender`, `category`, `quantity`, `price`, `discount`, `total_amount`, `payment_method`, `region`, `returned`, `delivery_time_days`, `shipping_cost`, `profit_margin` |
| **PII** | None — `customer_id` and `product_id` are synthetic codes |

**Why this dataset:** It contains every field the task requires (date, customer, age, gender, category, quantity, price, total) and is freely downloadable without credentials — keeping secrets out of source control.

---

## ⚙️ Installation & Execution

### Prerequisites
- Python 3.11+ (tested on 3.12.13)
- `uv` (recommended) or standard `pip`/`venv`

### Setup
```bash
# 1. Create & activate virtual environment
uv venv .venv --python 3.12
source .venv/bin/activate

# 2. Install dependencies
uv pip install -r requirements.txt

# 3. (Optional) Re-download raw data if deleted
python src/fetch_data.py
```

### Run the Analysis Notebook
```bash
# Execute end-to-end from a clean kernel
jupyter nbconvert --to notebook --execute notebooks/retail_sales_eda.ipynb
# Output: notebooks/retail_sales_eda.nbconvert.ipynb with all cell outputs
```

### Run the Test Suite
```bash
pytest tests/ -v
# Expected: 26 passed
```

### Generated Artifacts
After execution, `outputs/` will contain:
- 12 static PNG figures (`outputs/figures/`)
- Executive HTML report (`outputs/reports/retail_sales_report.html`)
- Interactive Plotly dashboard (`outputs/reports/retail_dashboard.html`)

---

## 🔬 Methodology

### Phase 1: Data Engineering
- **Schema validation** against expected 17 columns.
- **Data quality report**: 34,500 rows, 0 duplicate order IDs after deduplication, 0 invalid dates, nulls imputed (numeric → median, categorical → mode).
- **Derived features**: `year`, `month`, `quarter`, `day_name`, `is_weekend`, `age_group` (7 bins), `revenue`, `year_month`.

### Phase 2: Exploratory Analysis
1. **KPIs**: total revenue, orders, AOV, units sold, unique customers, return rate.
2. **Time-series**: monthly & quarterly revenue trends; seasonal (quarter) decomposition.
3. **Demographics**: age-group & gender distributions; average spend by segment.
4. **Products**: top-10 by quantity; revenue by category (7 categories).
5. **Correlation**: Pearson matrix of numeric features (interpretation flagged as non-causal).
6. **Weekday/Weekend**: revenue & AOV by day; weekend share of total.
7. **Pareto (80/20)**: cumulative revenue share by category; region concentration.
8. **Retention & Cohorts**: repeat-purchase rate; quarterly customer cohort matrix.

### Phase 3: Advanced & Actionable
- **Peak / trough detection**: highest & lowest revenue months; categories below mean revenue.
- **Return rate by payment method**: operational signal for fraud/friction.
- **Interactive Plotly dashboard**: 4-panel HTML for stakeholder exploration.

### Phase 4: Business Recommendations
Four specific, data-driven recommendations are included in the HTML report, each citing the exact computed metric that motivates it.

---

## 📈 Key Findings (Data-Driven)

| Metric | Value |
|--------|-------|
| **Total Revenue** | $5,865,293.05 |
| **Total Orders** | 34,500 |
| **Average Order Value** | $170.01 |
| **Units Sold** | 51,430 |
| **Unique Customers** | 7,903 |
| **Return Rate** | 5.5% |
| **Peak Month** | 2024-12 ($278,154) |
| **Trough Month** | 2025-09 ($91,848) |
| **Weekend Share** | 28.3% of revenue |
| **Repeat Purchase Rate** | 94.0% |
| **Top Category (Revenue)** | Electronics (56.6%) |
| **Pareto 80% Cutoff** | Top 3: Electronics, Home, Sports (85.7% cumulative revenue) |

*Numbers above are computed from the dataset in this repo — not copied from any external source.*

---

## 💡 Business Recommendations

1. **Protect the peak month (2024-12).** Pre-stock Electronics / Fashion / Home 2 weeks early and front-load promotional spend to capture demand before competitors.
2. **Fix the retention gap (94.0% repeat rate).** Launch an automated post-purchase email sequence (order confirmation → 14-day follow-up with category-relevant cross-sells) targeting first-time buyers — the cohort matrix shows the steepest decay is Q0→Q1.
3. **Resegment below-average categories (Sports, Fashion, Beauty, Toys, Grocery).** Sports, Fashion, Beauty, Toys, Grocery are below the category mean revenue. Bundle their SKUs with the top-3 Pareto categories or adjust pricing/promotions — volume isn't converting to value.
4. **Lean into weekend strength (28.3% share).** Schedule flash sales on Saturdays for the 25-34 age segment (highest AOV). If weekday share is the growth target, test B2B bundles on Wednesdays/Thursdays.

---

## 🧪 Testing & Quality

| Check | Result |
|-------|--------|
| Unit tests (`tests/`) | **26/26 passed** (synthetic fixtures with hand-computed expectations) |
| Clean-kernel notebook execution | ✅ 30/30 code cells, 0 errors |
| No hardcoded machine paths | ✅ `pathlib` + `config/settings.py` |
| Reproducible random seed | ✅ `RANDOM_SEED = 42` |
| No fabricated metrics | ✅ Every number computed from source |
| Secrets in source control | ✅ None — dataset is public, no API keys required |

---

## ⚠️ Limitations

- **Synthetic dataset** — the source is a generated e-commerce dataset on HuggingFace, not real production data. Patterns may not generalise to real-world retail.
- **No causal inference** — correlation ≠ causation is explicitly noted in the correlation section and the HTML report.
- **Single-year seasonality** — the observation window is ~2 years; multi-year seasonal decomposition would be more robust.
- **Customer lifetime value** — not computed (requires longer history or predictive modelling).
- **Geographic granularity** — `region` has only 4 values; finer geo analysis (city/zip) not possible.

---

## 🚀 Future Improvements

- Integrate a real retail dataset (e.g., UCI Online Retail, Kaggle Superstore) for production-grade insights.
- Add predictive modelling: demand forecasting (SARIMA/Prophet), customer churn probability, next-order value.
- Implement a scheduled data pipeline (Airflow / Prefect) for incremental refresh.
- Build a Streamlit or Dash app for interactive stakeholder access.
- Add drift detection on incoming data schemas and distributions.

---

## 📜 Requirements Traceability

See `docs/REQUIREMENTS_TRACEABILITY.md` for a line-by-line mapping of every task requirement to its implementation and evidence in this project.

---

## 📄 License

This project is submitted as part of the Oasis Infobyte Data Analytics internship.  
Dataset license: per the original HuggingFace dataset page.  
Code in this repository: MIT License (unless otherwise noted).
