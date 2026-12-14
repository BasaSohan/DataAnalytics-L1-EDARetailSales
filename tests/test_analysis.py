"""Unit tests for every reusable analysis function.

All expectations are computed by hand from the fixture DataFrames in conftest.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from analysis import (
    compute_kpis, descriptive_stats, monthly_sales, quarterly_sales,
    age_group_distribution, gender_distribution, avg_spend_by_gender,
    avg_spend_by_age_group, top_products_by_quantity, revenue_by_category,
    units_by_category, correlation_matrix, weekday_sales, weekend_vs_weekday,
    seasonal_performance, pareto_analysis, revenue_contribution_by_region,
    repeat_purchase_analysis, customer_cohort_by_quarter, identify_peaks_and_troughs,
)

# --- Hand-computed expected values from the clean_df fixture ---
# revenues: O1=100, O2=180, O3=100, O4=48, O5=40, O6=10  -> total 478
# quantity: 1+2+5+3+4+1 = 16 ; unique customers C1..C4 = 4 ; 6 orders


def test_compute_kpis(clean_df):
    k = compute_kpis(clean_df)
    assert k['total_orders'] == 6
    assert k['unique_customers'] == 4
    assert k['total_units_sold'] == 16
    assert k['total_revenue'] == pytest.approx(478.0)
    assert k['average_order_value'] == pytest.approx(478.0 / 6, abs=0.01)  # rounded to 2dp
    # returns: only O3 -> 1/6
    assert k['return_rate_pct'] == pytest.approx(100 / 6, abs=0.01)  # 1 returned order of 6 -> 16.67% (rounded)


def test_descriptive_stats_includes_required_measures(clean_df):
    s = descriptive_stats(clean_df)
    for col in ['mean', 'median', 'mode', 'std']:
        assert col in s.columns, f'expected {col} in descriptive stats'
    # mean of quantity = 16/6
    assert s.loc['quantity', 'mean'] == pytest.approx(16 / 6)


def test_monthly_sales_groups_correctly(clean_df):
    m = monthly_sales(clean_df)
    # 6 orders span 6 distinct months (Jan, Apr x2, Jul, Oct) -> 4 months? No:
    # Jan(2: O1,O2), Apr(2: O3,O4), Jul(O5), Oct(O6) -> 4 months
    assert len(m) == 4
    jan = m[m['year_month'] == '2024-01'].iloc[0]
    assert jan['revenue'] == pytest.approx(280.0)  # O1+O2 = 100+180
    assert jan['orders'] == 2


def test_quarterly_sales(clean_df):
    q = quarterly_sales(clean_df)
    # Q1: O1+O2 = 280 (2 orders); Q2: O3+O4 = 148; Q3: O5 = 40; Q4: O6 = 10
    assert set(q['quarter']) == {1, 2, 3, 4}
    q1 = q[q['quarter'] == 1].iloc[0]
    assert q1['revenue'] == pytest.approx(280.0)
    assert q['label'].str.contains('Q1').any()


def test_age_group_distribution(clean_df):
    d = age_group_distribution(clean_df)
    # right-closed bins: 30,28 -> 25-34 ; 40,45,45 -> 35-44 (45 lands in (35,45], not 45-54)
    assert d.loc['25-34'] == 3   # O1, O2 (30), O4 (28)
    assert d.loc['35-44'] == 3   # O3 (40), O5, O6 (45)
    assert d.get('45-54', 0) == 0
    assert d.sum() == 6


def test_gender_distribution(clean_df):
    d = gender_distribution(clean_df)
    # Male: O1,O2,O5,O6 = 4 ; Female: O3,O4 = 2
    assert d.loc['Male'] == 4
    assert d.loc['Female'] == 2


def test_top_products_by_quantity(clean_df):
    top = top_products_by_quantity(clean_df, n=10)
    # P1: qty 1+2=3 ; P2: 5+3=8 ; P3: 4+1=5  -> P2 first
    assert top.iloc[0]['product_id'] == 'P2'
    assert top.iloc[0]['total_units'] == 8
    assert top.iloc[0]['category'] == 'Toys'


def test_revenue_by_category(clean_df):
    r = revenue_by_category(clean_df)
    # Electronics 280, Toys 148, Beauty 50
    assert r.loc['Electronics'] == pytest.approx(280.0)
    assert r.loc['Toys'] == pytest.approx(148.0)
    assert r.loc['Beauty'] == pytest.approx(50.0)
    assert r.is_monotonic_decreasing  # sorted desc


def test_units_by_category(clean_df):
    u = units_by_category(clean_df)
    assert u.loc['Toys'] == 8  # 5+3
    assert u.loc['Beauty'] == 5


def test_correlation_matrix_is_square(clean_df):
    c = correlation_matrix(clean_df)
    assert c.shape[0] == c.shape[1]
    # a variable correlates with itself -> 1.0
    for col in c.columns:
        if c.loc[col, col] != c.loc[col, col]:  # NaN diagonal (constant col)
            assert col == 'year'
            continue
        assert c.loc[col, col] == pytest.approx(1.0)


def test_weekday_sales_ordering(clean_df):
    w = weekday_sales(clean_df)
    # Day names cover Mon..Sun (some empty -> reindexed, possibly NaN)
    assert list(w.index) == ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    # Friday O1=100 -> revenue 100
    assert w.loc['Friday', 'revenue'] == pytest.approx(100.0)


def test_weekend_vs_weekday(clean_df):
    info = weekend_vs_weekday(clean_df)
    # Weekends: O2(180), O4(48), O5(40) = 268 ; Weekdays: O1(100),O3(100),O6(10)=210
    assert info['weekend_revenue'] == pytest.approx(268.0)
    assert info['weekday_revenue'] == pytest.approx(210.0)
    assert info['weekend_share_pct'] == pytest.approx(268 / 478 * 100, abs=0.01)  # 56.07% (rounded)
    assert info['weekend_orders'] == 3
    assert info['weekday_orders'] == 3


def test_seasonal_performance(clean_df):
    s = seasonal_performance(clean_df)
    # Q1=Winter 280, Q2=Spring 148, Q3=Summer 40, Q4=Autumn 10
    assert s.loc['Winter', 'revenue'] == pytest.approx(280.0)
    assert s.loc['Spring', 'revenue'] == pytest.approx(148.0)
    assert s.loc['Summer', 'revenue'] == pytest.approx(40.0)
    assert s.loc['Autumn', 'revenue'] == pytest.approx(10.0)


def test_pareto_analysis(clean_df):
    p = pareto_analysis(clean_df)
    assert list(p['category']) == ['Electronics', 'Toys', 'Beauty']
    assert p['cumulative_pct'].iloc[0] == pytest.approx(280 / 478 * 100, abs=0.01)  # 58.58% (rounded)
    assert p['cumulative_pct'].iloc[-1] == pytest.approx(100.0)
    # share_pct sums to ~100
    assert p['share_pct'].sum() == pytest.approx(100.0, abs=0.5)


def test_revenue_contribution_by_region(clean_df):
    r = revenue_contribution_by_region(clean_df)
    # West: O1+O2+O5 = 320 ; East: O3+O4 = 148 ; North: O6 = 10
    assert r.loc['West'] == pytest.approx(320 / 478 * 100, abs=0.01)  # 66.95% (rounded)
    assert r.sum() == pytest.approx(100.0, abs=0.5)


def test_repeat_purchase_analysis(clean_df):
    info = repeat_purchase_analysis(clean_df)
    # C1 has 2 orders, C4 has 2 orders -> 2 repeat customers of 4
    assert info['total_customers'] == 4
    assert info['repeat_customers'] == 2
    assert info['repeat_pct'] == pytest.approx(50.0)
    assert info['max_orders_single_customer'] == 2


def test_customer_cohort_by_quarter(clean_df):
    c = customer_cohort_by_quarter(clean_df)
    # All customers' first purchases:
    # C1 -> 2024Q1, C2 -> 2024Q2, C3 -> 2024Q2, C4 -> 2024Q3
    assert '2024Q1' in c.index
    assert '2024Q2' in c.index
    # Q0 column should equal each cohort's first-quarter order count
    assert c.loc['2024Q1', 'Q0'] == 2   # C1: O1,O2
    assert c.loc['2024Q3', 'Q0'] == 1   # C4 first purchase Q3 (O5)


def test_identify_peaks_and_troughs(clean_df):
    p = identify_peaks_and_troughs(clean_df)
    # peak month = Jan (280), trough = Jul (40)
    assert p['peak_month'] == '2024-01'
    assert p['peak_revenue'] == pytest.approx(280.0)
    assert p['trough_month'] == '2024-10'  # Oct revenue = 10, the true minimum
    assert p['trough_revenue'] == pytest.approx(10.0)
    # below-average category: mean category rev = 478/3 = 159.33 -> Toys(148), Beauty(50)
    assert p['below_avg_categories'] == ['Toys', 'Beauty']
