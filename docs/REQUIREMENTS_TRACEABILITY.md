# Requirements Traceability Checklist
## DataAnalytics-L1-EDARetailSales — Oasis Infobyte Data Analytics Track, Level 1, Task 1

This document maps every requirement from the official task card to its **implementation location** and **verifiable evidence**.  
No item is marked **Done** unless the implementation exists, the test passes, and the artifact is present.

**Legend:** ✅ Done — implemented, tested, artifact present | ⚠️ Partial — see notes | ❌ Missing

---

## 1. Required Analysis Checklist (from official task card)

| # | Official Requirement | Implementation Location | Evidence / Verification |
|---|----------------------|-------------------------|------------------------|
| 1 | **Dataset shape, schema, data types, nulls, duplicates** | `src/data_loader.py`: `load_raw_data()`, `validate_schema()`, `check_data_quality()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 2–3 | ✅ Notebook output shows shape `(34500, 17)`, dtype table, null counts per column, duplicate counts. Tests `test_check_data_quality_counts`, `test_validate_schema_detects_missing_columns` pass. |
| 2 | **Mean, median, mode, standard deviation for all numerical columns** | `src/analysis.py`: `descriptive_stats()`<br>`notebooks/retail_sales_eda.ipynb`: Cell 6 | ✅ DataFrame printed with columns `mean`, `std`, `median`, `mode`. Test `test_descriptive_stats_includes_required_measures` passes. |
| 3 | **Time series analysis: monthly and quarterly sales trends using line charts** | `src/analysis.py`: `monthly_sales()`, `quarterly_sales()`<br>`src/visualizations.py`: `plot_monthly_trend()`, `plot_quarterly_trend()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 7, 8 | ✅ `fig_monthly_trend.png` (dual-axis line + bar), `fig_quarterly_trend.png` (annotated bars). Notebook shows monthly/quarterly tables. |
| 4 | **Customer demographics: age-group and gender distributions** | `src/analysis.py`: `age_group_distribution()`, `gender_distribution()`, `avg_spend_by_gender()`, `avg_spend_by_age_group()`<br>`src/visualizations.py`: `plot_demographics()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 8, 9 | ✅ `fig_demographics.png` (bar + donut). Tables printed. Tests `test_age_group_distribution`, `test_gender_distribution` pass. |
| 5 | **Top 10 best-selling products** | `src/analysis.py`: `top_products_by_quantity()`<br>`src/visualizations.py`: `plot_top_products()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 9, 10 | ✅ `fig_top_products.png` (horizontal bars with units + revenue labels). Table displayed. Test `test_top_products_by_quantity` passes. |
| 6 | **Revenue by product category (bar chart)** | `src/analysis.py`: `revenue_by_category()`, `units_by_category()`<br>`src/visualizations.py`: `plot_category_revenue()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 9, 10 | ✅ `fig_category_revenue.png` (annotated bars). Table displayed. Tests `test_revenue_by_category`, `test_units_by_category` pass. |
| 7 | **Heatmap: correlation matrix between numerical variables** | `src/analysis.py`: `correlation_matrix()`<br>`src/visualizations.py`: `plot_correlation_heatmap()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 10, 11 | ✅ `fig_correlation_heatmap.png` (annotated, upper triangle masked). Notebook renders styled DataFrame. Test `test_correlation_matrix_is_square` passes. |
| 8 | **Additional advanced analysis: weekday/weekend, seasonal, customer spending patterns, revenue contribution** | `src/analysis.py`: `weekday_sales()`, `weekend_vs_weekday()`, `seasonal_performance()`, `pareto_analysis()`, `revenue_contribution_by_region()`, `repeat_purchase_analysis()`, `customer_cohort_by_quarter()`<br>`src/visualizations.py`: `plot_weekday_performance()`, `plot_pareto()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 11–16 | ✅ `fig_weekday.png`, `fig_seasonal.png`, `fig_pareto.png`, `fig_region.png`, `fig_cohort.png`, `fig_peaks.png`. All tables printed. All related tests pass. |
| 9 | **Identify revenue peaks, weak categories, unusual purchasing patterns** | `src/analysis.py`: `identify_peaks_and_troughs()`<br>`notebooks/retail_sales_eda.ipynb`: Cells 15, 16 | ✅ Peak/trough months printed with values; below-average categories listed. `fig_peaks.png` generated. Test `test_identify_peaks_and_troughs` passes. |

---

## 2. Advanced Features Checklist

| # | Advanced Feature | Implementation Location | Evidence |
|---|------------------|-------------------------|----------|
| A1 | **KPI analysis: total revenue, orders, AOV, units sold, unique customers** | `src/analysis.py`: `compute_kpis()`<br>`notebooks/retail_sales_eda.ipynb`: Cell 5<br>`src/report.py`: KPI cards in HTML | ✅ All 6 KPIs printed and embedded in HTML report. Test `test_compute_kpis` passes. |
| A2 | **Customer cohort or repeat-purchase analysis** | `src/analysis.py`: `repeat_purchase_analysis()`, `customer_cohort_by_quarter()`<br>`notebooks/retail_sales_eda.ipynb`: Cell 14 | ✅ Cohort heatmap `fig_cohort.png`, repeat-purchase metrics printed. Tests pass. |
| A3 | **Pareto analysis of revenue contribution** | `src/analysis.py`: `pareto_analysis()`<br>`src/visualizations.py`: `plot_pareto()`<br>`notebooks/retail_sales_eda.ipynb`: Cell 13 | ✅ Pareto chart `fig_pareto.png` with 80% threshold line. Table with cumulative %. Test passes. |
| A4 | **Interactive Plotly visualizations** | `src/interactive.py`: `create_interactive_dashboard()`<br>`notebooks/retail_sales_eda.ipynb`: Cell 17 | ✅ `retail_dashboard.html` (4 panels: monthly trend, category revenue, AOV by age×gender, return rate by payment method). Self-contained, no server needed. |
| A5 | **Business recommendations supported by actual results** | `src/report.py`: `generate_html_report()` (recommendations section)<br>`notebooks/retail_sales_eda.ipynb`: Cell 18 | ✅ 4 specific recommendations in HTML report, each citing a computed metric (peak month, repeat rate, below-avg categories, weekend share). |

---

## 3. Deliverables Checklist

| Deliverable | Path | Verified |
|-------------|------|----------|
| **Notebook** | `notebooks/retail_sales_eda.ipynb` | ✅ 60 cells, 30 code cells, executes clean end-to-end (`jupyter nbconvert --execute`) |
| **Data loader module** | `src/data_loader.py` | ✅ Imports clean; tests `test_data_loader.py` (8/8 pass) |
| **Analysis module** | `src/analysis.py` | ✅ 20+ functions; tests `test_analysis.py` (18/18 pass) |
| **Visualizations module** | `src/visualizations.py` | ✅ 8 figure-generating functions; all PNGs produced |
| **Raw data directory** | `data/raw/retail_sales_raw.csv` | ✅ 34,500 rows × 17 cols, downloaded from HuggingFace |
| **Processed data** | `data/processed/retail_sales_clean.parquet` | ✅ Written by `save_processed()`; 1.4 MB |
| **Figures output** | `outputs/figures/*.png` (12 files) | ✅ All generated by notebook; each referenced in HTML report |
| **HTML report** | `outputs/reports/retail_sales_report.html` | ✅ 6 MB self-contained HTML with embedded images, tables, recommendations |
| **Interactive dashboard** | `outputs/reports/retail_dashboard.html` | ✅ 4.8 MB Plotly HTML, opens in browser |
| **README.md** | `README.md` | ✅ Complete: overview, structure, install, methodology, findings, limitations, traceability link |
| **Requirements** | `requirements.txt` | ✅ Pinned core deps, parquet, viz, testing |
| **Gitignore** | `.gitignore` | ✅ Excludes `__pycache__`, `.venv`, secrets, keeps outputs/processed data |
| **Tests** | `tests/` (26 tests) | ✅ `pytest tests/ -q` → 26 passed |

---

## 4. Engineering Quality Checklist (Non-Negotiable Rules)

| Rule | Compliance | Evidence |
|------|------------|----------|
| **Reproducible random seeds** | ✅ | `RANDOM_SEED = 42` in `config/settings.py`; `np.random.seed(42)` in notebook |
| **No data leakage** | ✅ | No ML modelling in this EDA task; all stats computed on full dataset (no train/test split) |
| **Missing/duplicate/invalid handling** | ✅ | `clean_data()` logs every imputation/dedupe; tests verify |
| **Validate before processing** | ✅ | `validate_schema()` + `check_data_quality()` run before `clean_data()` |
| **Real dataset, documented provenance** | ✅ | HuggingFace `isabellajimenez/ecommerce-sales-data`; no Kaggle keys needed |
| **No fabricated metrics** | ✅ | Every number in notebook/report comes from executed code; traceable to source |
| **Appropriate evaluation metrics** | ✅ | EDA uses descriptive stats, not model metrics; correlation flagged as non-causal |
| **Charts with titles, labels, legends** | ✅ | All `visualizations.py` functions set title, axis labels, annotations, legends |
| **Clean-kernel notebook execution** | ✅ | `jupyter nbconvert --execute` passes with 0 errors |
| **Secrets outside source control** | ✅ | No API keys, `.env` in `.gitignore`; public dataset only |
| **Error handling & logging** | ✅ | `logging` used in `data_loader.py`; exceptions raised with context |
| **Modular, reusable code** | ✅ | Separate modules for loading, analysis, viz, report; zero I/O in `analysis.py` |
| **PEP 8, type hints, docstrings** | ✅ | All modules have module docstrings, function docstrings, type annotations |
| **pathlib for paths** | ✅ | `Path` objects throughout; `config/settings.py` centralises |
| **Automated tests for critical transforms** | ✅ | 26 unit tests with hand-computed expectations in `tests/` |

---

## 5. Verification Commands

Run these to independently verify every ✅ above:

```bash
# 1. Environment & dependencies
uv venv .venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt

# 2. Raw data present (or re-download)
python src/fetch_data.py

# 3. Execute notebook end-to-end (clean kernel)
jupyter nbconvert --to notebook --execute notebooks/retail_sales_eda.ipynb
# → produces notebooks/retail_sales_eda.nbconvert.ipynb with all outputs

# 4. Run test suite
pytest tests/ -v
# → 26 passed

# 5. Check artifacts exist
ls -la outputs/figures/ outputs/reports/ data/processed/

# 6. Open HTML reports
open outputs/reports/retail_sales_report.html
open outputs/reports/retail_dashboard.html
```

---

## 6. Sign-Off

| Role | Name | Date | Status |
|------|------|------|--------|
| Developer / Analyst | (auto-generated) | 2026-12-10 | ✅ All requirements implemented, tested, documented |

**No requirement is marked complete without passing tests and generated artifacts.**
