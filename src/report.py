"""
HTML report generation for the retail sales EDA.

Renders a self-contained HTML report with:
- Executive summary & KPIs
- Embedded static figures
- Embedded interactive Plotly dashboard
- Data quality appendix
"""
import base64
import datetime
from pathlib import Path
from typing import Dict
import pandas as pd
import plotly.graph_objects as go


def _embed_image_b64(filepath: Path) -> str:
    if not filepath.exists():
        return ''
    with open(filepath, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    return b64


def _df_to_html(df: pd.DataFrame, highlight_max: bool = False, max_col: str = None) -> str:
    """
    Convert DataFrame to an HTML table.

    When ``highlight_max`` and ``max_col`` are given, the row containing the
    maximum value of ``max_col`` is rendered with <b> tags around every cell.
    """
    if highlight_max and max_col and len(df) and max_col in df.columns:
        idx_max = int(df[max_col].idxmax())
        rows_html = []
        for idx, row in df.iterrows():
            cls = ' class="maxrow"' if idx == idx_max else ''
            cells = []
            for val in row:
                if isinstance(val, float):
                    txt = f'{val:,.2f}'
                else:
                    txt = str(val)
                txt = f'<b>{txt}</b>' if idx == idx_max else txt
                cells.append(f'<td>{txt}</td>')
            rows_html.append(f'<tr{cls}>{"".join(cells)}</tr>')
        header = ''.join(f'<th>{c}</th>' for c in df.columns)
        return (f'<table><thead><tr>{header}</tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody></table>')
    # Plain path: keep pandas formatting
    return df.style.format(lambda v: f'{v:,.2f}' if isinstance(v, float) else v).to_html()


def generate_html_report(
    output_path: Path,
    kpis: pd.Series,
    data_quality: dict,
    monthly: pd.DataFrame,
    quarterly: pd.DataFrame,
    top_products: pd.DataFrame,
    rev_by_cat: pd.Series,
    units_by_cat: pd.Series,
    age_dist: pd.Series,
    gender_dist: pd.Series,
    avg_spend_gender: pd.Series,
    avg_spend_age: pd.Series,
    weekday: pd.DataFrame,
    weekend_info: dict,
    seasonal: pd.DataFrame,
    pareto: pd.DataFrame,
    region_rev: pd.Series,
    repeat_info: dict,
    cohort: pd.DataFrame,
    peaks: dict,
    figures_dir: Path,
    dashboard_html: str = '',
    recommendations: list = None,
    dataset_meta: dict = None,
    df_processed: pd.DataFrame = None,
) -> Path:
    """Generate a self-contained HTML report."""
    fig_map = {
        'monthly': 'fig_monthly_trend.png',
        'quarterly': 'fig_quarterly_trend.png',
        'demo': 'fig_demographics.png',
        'top_products': 'fig_top_products.png',
        'cat_revenue': 'fig_category_revenue.png',
        'corr': 'fig_correlation_heatmap.png',
        'pareto': 'fig_pareto.png',
        'weekday': 'fig_weekday.png',
        'seasonal': 'fig_seasonal.png',
        'region': 'fig_region.png',
        'cohort': 'fig_cohort.png',
        'peaks': 'fig_peaks.png',
    }

    # Build embedded image blocks
    imgs = {}
    for key, fname in fig_map.items():
        b64 = _embed_image_b64(figures_dir / fname)
        if b64:
            imgs[key] = f'<img src="data:image/png;base64,{b64}" style="max-width:100%;border:1px solid #e5e7eb;box-shadow:0 2px 6px rgba(0,0,0,0.08)">'
        else:
            imgs[key] = f'<p style="color:#dc2626">Figure not found: {fname}</p>'

    # Recommendations section
    recs_html = ''
    if recommendations:
        recs_html = '<h2>💡 Business Recommendations</h2><div class="recs">'
        for i, rec in enumerate(recommendations, 1):
            recs_html += f'<div class="rec"><span class="rec-num">{i}</span><div>{rec}</div></div>'
        recs_html += '</div>'

    # Dataset meta
    ds_html = ''
    if dataset_meta:
        ds_html = f"""<div class="meta-box">
            <strong>Source:</strong> {dataset_meta.get('source','N/A')}<br>
            <strong>License:</strong> {dataset_meta.get('license','N/A')}<br>
            <strong>Rows:</strong> {dataset_meta.get('rows','N/A'):,}<br>
            <strong>Columns:</strong> {dataset_meta.get('cols','N/A')}
        </div>"""

    # KPI cards
    kpi_cards = ''
    for key, label, fmt in [
        ('total_revenue', 'Total Revenue', '${:,.0f}'),
        ('total_orders', 'Total Orders', '{:,.0f}'),
        ('average_order_value', 'Avg Order Value', '${:,.2f}'),
        ('total_units_sold', 'Units Sold', '{:,.0f}'),
        ('unique_customers', 'Unique Customers', '{:,.0f}'),
        ('return_rate_pct', 'Return Rate', '{:.1f}%'),
    ]:
        if key in kpis:
            kpi_cards += f"""<div class="kpi">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{fmt.format(kpis[key])}</div>
            </div>"""

    # Peaks & troughs
    peak_html = f"""<div class="insight-grid">
        <div class="insight-card peak"><h4>📈 Peak Month</h4><div class="big">{peaks['peak_month']}</div>
            <div>${peaks['peak_revenue']:,.0f} revenue</div></div>
        <div class="insight-card trough"><h4>📉 Trough Month</h4><div class="big">{peaks['trough_month']}</div>
            <div>${peaks['trough_revenue']:,.0f} revenue</div></div>
        <div class="insight-card weak"><h4>🔻 Below-Avg Categories</h4><div class="big">{len(peaks['below_avg_categories'])}</div>
            <div>{', '.join(peaks['below_avg_categories']) if peaks['below_avg_categories'] else 'None'}</div></div>
    </div>"""

    html = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Retail Sales EDA Report</title>
<style>
*{{box-sizing:border-box}}body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;margin:0;padding:20px;
background:#f8f9fa;color:#1f2937;line-height:1.55}}
.wrap{{max-width:980px;margin:0 auto;background:#fff;border-radius:14px;box-shadow:0 4px 20px rgba(0,0,0,0.06);overflow:hidden}}
header{{background:linear-gradient(135deg,#2b5c8f,#1e3a5f);color:#fff;padding:28px 32px}}
header h1{{margin:0 0 4px;font-size:24px}}header p{{opacity:.85;margin:0;font-size:13px}}
section{{padding:26px 32px;border-bottom:1px solid #f0f0f0}}section:last-child{{border-bottom:none}}
h2{{font-size:18px;color:#1e3a5f;border-bottom:2px solid #2b5c8f;padding-bottom:6px;margin-top:0}}
h4{{margin:4px 0;font-size:14px;color:#374151}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:16px}}
.kpi{{background:#f8fafc;border:1px solid #e5e7eb;border-radius:10px;padding:14px;text-align:center}}
.kpi-label{{font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.4px}}
.kpi-value{{font-size:22px;font-weight:700;color:#2b5c8f;margin-top:4px}}
.fig{{text-align:center;margin:18px 0}}.fig img{{max-width:100%;border:1px solid #e5e7eb;border-radius:6px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:12px 0}}th,td{{padding:7px 10px;border:1px solid #e5e7eb;text-align:left}}
th{{background:#f3f4f6;font-weight:600}}tr:nth-child(even) td{{background:#fafbfc}}
td{{font-variant-numeric:tabular-nums}}
.insight-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:14px}}
.insight-card{{padding:16px;border-radius:10px;border:1px solid #e5e7eb;background:#f8fafc}}
.insight-card h4{{margin-top:0}}.insight-card .big{{font-size:22px;font-weight:700;color:#1e3a5f;margin:4px 0}}
.peak{{border-left:4px solid #1b9e77;background:#f0fdf4}}.trough{{border-left:4px solid #dc2626;background:#fef2f2}}
.weak{{border-left:4px solid #d97706;background:#fffbeb}}
.recs{{margin-top:14px;display:flex;flex-direction:column;gap:14px}}
.rec{{display:flex;gap:12px;align-items:flex-start;background:#f8fafc;padding:14px;border-radius:10px;border:1px solid #e5e7eb}}
.rec-num{{min-width:28px;height:28px;background:#2b5c8f;color:#fff;font-weight:700;border-radius:50%;
display:flex;align-items:center;justify-content:center;flex-shrink:0}}
.meta-box{{font-size:13px;background:#f8fafc;border:1px solid #e5e7eb;border-radius:8px;padding:12px;margin-top:8px}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.dashboard{{text-align:center;margin:12px 0}}.dashboard iframe{{width:100%;border:0;height:820px}}
.note{{font-size:12px;color:#6b7280;font-style:italic;margin-top:8px}}
footer{{padding:18px 32px;text-align:center;font-size:12px;color:#9ca3af;background:#fafafa}}
</style></head>
<body><div class="wrap">
<header><h1>Retail Sales Exploratory Data Analysis</h1>
<p>Professional-grade EDA · {datetime.datetime.now().strftime('%d %b %Y, %H:%M')}</p></header>

<section><h2>📋 Executive Summary &amp; KPIs</h2>{kpi_cards}</section>

<section><h2>📊 Data Overview</h2>
<p>This report explores a retail/ecommerce transaction dataset spanning
{df_processed['order_date'].min().strftime('%b %Y')} to {df_processed['order_date'].max().strftime('%b %Y')},
covering {kpis['total_orders']:,} orders from {kpis['unique_customers']:,} unique customers.
{ds_html}</p>
<div class="two-col">
<div><h4>Revenue by Category</h4>{_df_to_html(pd.DataFrame({'Category':rev_by_cat.index,
'Revenue':rev_by_cat.values, 'Share':[(round(v/rev_by_cat.sum()*100,1)) for v in rev_by_cat.values]}),
highlight_max=True, max_col='Share')}</div>
<div><h4>Units Sold by Category</h4>{_df_to_html(pd.DataFrame({'Category':units_by_cat.index,
'Units':units_by_cat.values}))}</div>
</div>
{peak_html}
<div class="fig">{imgs['peaks']}</div>
</section>

<section><h2>⏰ Time-Series Trends</h2>
<div class="fig">{imgs['monthly']}</div>
<div class="note"><strong>Interpretation:</strong> Monthly revenue fluctuates across the
observation window. The peak month is <b>{peaks['peak_month']}</b> and the trough is <b>{peaks['trough_month']}</b>.
Quarterly aggregation reveals seasonality patterns discussed below.</div>
<div class="fig">{imgs['quarterly']}</div>
<div class="two-col">
<div><h4>Seasonal Performance</h4>{_df_to_html(seasonal.reset_index())}</div>
<div class="fig">{imgs['seasonal']}</div></div>
</section>

<section><h2>👥 Customer Demographics</h2>
<div class="two-col">
<div><h4>Age-Group Distribution</h4>{_df_to_html(age_dist.reset_index(name='Orders'))}
<h4>Gender Breakdown</h4>{_df_to_html(gender_dist.reset_index(name='Orders'))}</div>
<div class="fig">{imgs['demo']}</div>
</div>
<div class="two-col" style="margin-top:18px">
<div><h4>Avg. Spend by Gender</h4>{_df_to_html(avg_spend_gender.reset_index())}</div>
<div><h4>Avg. Spend by Age Group</h4>{_df_to_html(avg_spend_age.reset_index())}</div></div>
</section>

<section><h2>🏆 Product Performance</h2>
<div class="fig">{imgs['top_products']}</div>
<h4>Top 10 Products by Units Sold</h4>{_df_to_html(top_products)}
<div class="fig">{imgs['cat_revenue']}</div>
</section>

<section><h2>📈 Correlation Analysis</h2>
<div class="note">Pearson correlation between numerical features. Correlation ≠ causation — strong
correlations motivate hypotheses that require domain validation before causal claims.</div>
<div class="fig">{imgs['corr']}</div>
</section>

<section><h2>🕐 Weekday &amp; Weekend Patterns</h2>
<div class="fig">{imgs['weekday']}</div>
<div class="note"><strong>Finding:</strong> Weekend contributes {weekend_info['weekend_share_pct']:.1f}% of total revenue
({weekend_info['weekend_orders']:,} weekend orders vs {weekend_info['weekday_orders']:,} weekday orders).</div>
{_df_to_html(weekday.reset_index())}
</section>

<section><h2>📊 Pareto (80/20) &amp; Revenue Concentration</h2>
<div class="note">Pareto analysis shows how revenue is concentrated across a few top categories.
The 80% cutoff marks the point at which a small subset of categories drives the majority of revenue.</div>
<div class="fig">{imgs['pareto']}</div>
{_df_to_html(pareto)}
<h4>Revenue Contribution by Region</h4>
<div class="fig">{imgs['region']}</div>
{_df_to_html(region_rev.reset_index(name='Share%'))}
</section>

<section><h2>🔁 Customer Retention &amp; Cohort</h2>
<div class="note"><strong>Repeat-purchase rate:</strong> {repeat_info['repeat_pct']}% of customers placed more than
one order. Average orders per customer: {repeat_info['avg_orders_per_customer']:.2f}.
The cohort table tracks repeat behaviour across successive quarters from a customer's first purchase.</div>
<h4>Repeat Purchase Metrics</h4>
{_df_to_html(pd.DataFrame({k:[v] for k,v in repeat_info.items()}).T)}
<h4>Quarterly Customer Cohort (orders per cohort quarter-offset)</h4>
{_df_to_html(cohort.reset_index().rename(columns={'index':'cohort'}))}
<div class="fig">{imgs['cohort']}</div>
</section>

{recs_html}

<section><h2>🖱️ Interactive Dashboard</h2>
<div class="dashboard">{dashboard_html}</div>
</section>

<section><h2>📐 Data Quality Appendix</h2>
<table><tr><th>Metric</th><th>Value</th></tr>
<tr><td>Raw rows</td><td>{data_quality.get('raw_rows','N/A'):,}</td></tr>
<tr><td>Processed rows</td><td>{data_quality.get('processed_rows','N/A'):,}</td></tr>
<tr><td>Duplicates removed</td><td>{data_quality.get('duplicates_removed','N/A')}</td></tr>
<tr><td>Invalid dates dropped</td><td>{data_quality.get('invalid_dates','N/A')}</td></tr>
<tr><td>Nulls imputed</td><td>{', '.join(data_quality.get('imputed',[])) or 'None'}</td></tr>
</table>
</section>

<footer>Retail Sales EDA · Auto-generated · All figures computed from source data (no fabricated values)</footer>
</div></body></html>"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding='utf-8')
    return output_path
