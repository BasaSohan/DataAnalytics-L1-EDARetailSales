"""
Analysis functions for retail sales EDA.

All functions are pure / reusable and operate on a cleaned DataFrame.
No I/O happens here; the notebook orchestrates.
"""
import pandas as pd
import numpy as np
from typing import Optional


# ---------------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------------

def compute_kpis(df: pd.DataFrame) -> pd.Series:
    """Compute headline KPIs from a cleaned retail sales DataFrame."""
    kpis = pd.Series({
        'total_revenue': round(df['revenue'].sum(), 2),
        'total_orders': int(df['order_id'].nunique()),
        'average_order_value': round(df['revenue'].sum() / df['order_id'].nunique(), 2),
        'total_units_sold': int(df['quantity'].sum()),
        'unique_customers': int(df['customer_id'].nunique()),
        'return_rate_pct': round((df['returned'] == 'yes').mean() * 100, 2),
        'avg_discount_pct': round(df['discount'].mean() * 100, 2),
    })
    return kpis


# ---------------------------------------------------------------------------
# Descriptive statistics
# ---------------------------------------------------------------------------

def descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Return a descriptive statistics table for all numeric columns."""
    num_df = df.select_dtypes(include=[np.number])
    stats = num_df.describe().T
    stats['median'] = num_df.median()
    stats['std'] = num_df.std()
    # mode is not in describe; compute separately
    modes = num_df.apply(lambda s: s.mode().iloc[0] if not s.mode().empty else np.nan, axis=0)
    stats['mode'] = modes
    return stats


# ---------------------------------------------------------------------------
# Time series
# ---------------------------------------------------------------------------

def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and orders by month."""
    monthly = df.groupby('year_month').agg(
        revenue=('revenue', 'sum'),
        orders=('order_id', 'nunique'),
        units=('quantity', 'sum')
    ).reset_index()
    monthly['year_month'] = monthly['year_month'].astype(str)
    return monthly


def quarterly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and orders by quarter."""
    q = df.groupby([
        df['order_date'].dt.year.rename('year'),
        df['order_date'].dt.quarter.rename('quarter')
    ]).agg(
        revenue=('revenue', 'sum'),
        orders=('order_id', 'nunique')
    ).reset_index()
    q['label'] = q['year'].astype(int).astype(str) + ' Q' + q['quarter'].astype(int).astype(str)
    return q


# ---------------------------------------------------------------------------
# Customer demographics
# ---------------------------------------------------------------------------

def age_group_distribution(df: pd.DataFrame) -> pd.Series:
    """Count of customers per age group."""
    return df['age_group'].value_counts()


def gender_distribution(df: pd.DataFrame) -> pd.Series:
    """Count of orders per gender."""
    return df['customer_gender'].value_counts()


def avg_spend_by_gender(df: pd.DataFrame) -> pd.Series:
    """Average revenue per customer by gender."""
    return df.groupby('customer_gender')['revenue'].mean().round(2)


def avg_spend_by_age_group(df: pd.DataFrame) -> pd.Series:
    """Average revenue per customer by age group."""
    return df.groupby('age_group')['revenue'].mean().round(2)


# ---------------------------------------------------------------------------
# Product analysis
# ---------------------------------------------------------------------------

def top_products_by_quantity(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N products by total units sold."""
    return (
        df.groupby(['product_id', 'category'])
        .agg(total_units=('quantity', 'sum'), total_revenue=('revenue', 'sum'))
        .reset_index()
        .sort_values('total_units', ascending=False)
        .head(n)
    )


def revenue_by_category(df: pd.DataFrame) -> pd.Series:
    """Total revenue per product category."""
    return df.groupby('category')['revenue'].sum().round(2).sort_values(ascending=False)


def units_by_category(df: pd.DataFrame) -> pd.Series:
    """Total units sold per product category."""
    return df.groupby('category')['quantity'].sum().sort_values(ascending=False)


# ---------------------------------------------------------------------------
# Correlation
# ---------------------------------------------------------------------------

def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation among numeric columns."""
    return df.select_dtypes(include=[np.number]).corr()


# ---------------------------------------------------------------------------
# Advanced analysis
# ---------------------------------------------------------------------------

def weekday_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Average revenue per day-of-week."""
    weekday = df.groupby('day_name').agg(
        revenue=('revenue', 'sum'),
        orders=('order_id', 'nunique')
    ).reindex(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
    weekday['avg_order_value'] = (weekday['revenue'] / weekday['orders']).round(2)
    return weekday


def weekend_vs_weekday(df: pd.DataFrame) -> dict:
    """Compare revenue on weekends vs weekdays."""
    weekend = df[df['is_weekend']]
    weekday = df[~df['is_weekend']]
    return {
        'weekend_revenue': round(weekend['revenue'].sum(), 2),
        'weekday_revenue': round(weekday['revenue'].sum(), 2),
        'weekend_share_pct': round(weekend['revenue'].sum() / df['revenue'].sum() * 100, 2),
        'weekend_orders': int(weekend['order_id'].nunique()),
        'weekday_orders': int(weekday['order_id'].nunique()),
    }


def seasonal_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue by season (quarter-based)."""
    season_map = {1: 'Winter', 2: 'Spring', 3: 'Summer', 4: 'Autumn'}
    d = df.copy()
    d['season'] = d['quarter'].map(season_map)
    return (
        d.groupby('season')
        .agg(revenue=('revenue', 'sum'), orders=('order_id', 'nunique'))
        .reindex(['Winter', 'Spring', 'Summer', 'Autumn'])
    )


def pareto_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute cumulative revenue share per category for Pareto (80/20) analysis.

    Returns a DataFrame sorted by descending revenue with a 'cumulative_pct' column.
    """
    rev = revenue_by_category(df).reset_index(name='revenue')
    total = rev['revenue'].sum()
    rev = rev.sort_values('revenue', ascending=False).reset_index(drop=True)
    rev['cumulative_revenue'] = rev['revenue'].cumsum()
    rev['cumulative_pct'] = (rev['cumulative_revenue'] / total * 100).round(2)
    rev['share_pct'] = (rev['revenue'] / total * 100).round(2)
    return rev


def revenue_contribution_by_region(df: pd.DataFrame) -> pd.Series:
    """Revenue share by region."""
    rev = df.groupby('region')['revenue'].sum()
    return (rev / rev.sum() * 100).round(2).sort_values(ascending=False)


def repeat_purchase_analysis(df: pd.DataFrame) -> dict:
    """Analyze customer repeat purchase behaviour."""
    orders_per_customer = df.groupby('customer_id')['order_id'].nunique()
    total_customers = orders_per_customer.size
    repeat = int((orders_per_customer >= 2).sum())
    avg_orders = orders_per_customer.mean()
    return {
        'total_customers': total_customers,
        'repeat_customers': repeat,
        'repeat_pct': round(repeat / total_customers * 100, 2),
        'avg_orders_per_customer': round(avg_orders, 2),
        'max_orders_single_customer': int(orders_per_customer.max()),
    }


def customer_cohort_by_quarter(df: pd.DataFrame) -> pd.DataFrame:
    """
    Define customer cohorts by the quarter of their first purchase,
    then count repeat orders in each subsequent quarter.

    Returns a matrix: rows = cohort quarter, columns = quarter offset (Q0, Q1, ...).
    """
    first_purchase = df.groupby('customer_id')['order_date'].min().reset_index(name='first_date')
    first_purchase['cohort'] = first_purchase['first_date'].dt.to_period('Q')
    cohort_map = first_purchase.set_index('customer_id')['cohort']

    d = df.merge(cohort_map, on='customer_id')
    d['offset'] = (d['order_date'].dt.to_period('Q') - d['cohort']).apply(lambda x: x.n)
    matrix = d.groupby(['cohort', 'offset'])['order_id'].nunique().unstack(fill_value=0)
    matrix.columns = [f"Q{c}" for c in matrix.columns]
    matrix.index = matrix.index.astype(str)
    return matrix


def identify_peaks_and_troughs(df: pd.DataFrame) -> dict:
    """Identify revenue peak and trough months and weak categories."""
    monthly = monthly_sales(df)
    peak_month = monthly.loc[monthly['revenue'].idxmax(), 'year_month']
    trough_month = monthly.loc[monthly['revenue'].idxmin(), 'year_month']
    weak_cats = revenue_by_category(df)
    weak_cats = weak_cats[weak_cats < weak_cats.mean()]
    return {
        'peak_month': peak_month,
        'peak_revenue': float(monthly.loc[monthly['revenue'].idxmax(), 'revenue']),
        'trough_month': trough_month,
        'trough_revenue': float(monthly.loc[monthly['revenue'].idxmin(), 'revenue']),
        'below_avg_categories': list(weak_cats.index),
    }
