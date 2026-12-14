"""
Visualization generation functions for retail sales EDA.

Produces publication-grade figures:
- Uses consistent brand-neutral palette
- Clear titles, axis labels, legends, annotations
- Saves static PNGs and optional interactive HTMLs
- Follows dataviz principles (no pure black, deliberate color choices)
"""
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Global style setup
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['figure.dpi'] = 150
sns.set_theme(style="whitegrid", palette="muted")

# Custom cohesive palette
COLORS = {
    'primary': '#2b5c8f',       # Slate blue
    'secondary': '#d95f02',     # Terracotta / accent
    'tertiary': '#7570b3',      # Muted purple
    'success': '#1b9e77',       # Soft green
    'neutral': '#666666',       # Medium gray
    'light_bg': '#f8f9fa',
    'bar_colors': ['#2b5c8f', '#417bb8', '#5b98db', '#7db5e8', '#a3d0f5', '#c8e4fa', '#e1f0fc'],
}


def save_fig(fig, filepath: Path, close: bool = True):
    """Save matplotlib figure with tight bounding box."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(filepath, bbox_inches='tight', dpi=150)
    if close:
        plt.close(fig)


def plot_monthly_trend(monthly_df: pd.DataFrame, output_path: Path):
    """Line chart showing monthly revenue and order volume trends."""
    fig, ax1 = plt.subplots(figsize=(12, 5))

    # Revenue line
    color_rev = COLORS['primary']
    ax1.set_xlabel('Month', fontweight='bold')
    ax1.set_ylabel('Total Revenue ($)', color=color_rev, fontweight='bold')
    line1 = ax1.plot(monthly_df['year_month'], monthly_df['revenue'], color=color_rev,
                     marker='o', linewidth=2.5, markersize=5, label='Revenue ($)')
    ax1.tick_params(axis='y', labelcolor=color_rev)
    ax1.yaxis.set_major_formatter('${x:,.0f}')
    plt.xticks(rotation=45, ha='right')

    # Secondary axis: Orders
    ax2 = ax1.twinx()
    color_ord = COLORS['secondary']
    ax2.set_ylabel('Order Count', color=color_ord, fontweight='bold')
    line2 = ax2.plot(monthly_df['year_month'], monthly_df['orders'], color=color_ord,
                     marker='s', linewidth=2, linestyle='--', markersize=4, label='Orders')
    ax2.tick_params(axis='y', labelcolor=color_ord)
    ax2.grid(False)

    # Title & annotations
    plt.title('Monthly Retail Revenue and Order Volume Trends (2023–2025)', pad=15)
    
    # Legend
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', frameon=True)

    save_fig(fig, output_path)


def plot_quarterly_trend(quarterly_df: pd.DataFrame, output_path: Path):
    """Bar chart of quarterly revenue."""
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(quarterly_df['label'], quarterly_df['revenue'], color=COLORS['primary'], width=0.6)
    ax.set_title('Quarterly Revenue Performance', pad=15)
    ax.set_xlabel('Quarter', fontweight='bold')
    ax.set_ylabel('Revenue ($)', fontweight='bold')
    ax.yaxis.set_major_formatter('${x:,.0f}')
    plt.xticks(rotation=30, ha='right')

    # Add data labels
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'${height:,.0f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=8)

    save_fig(fig, output_path)


def plot_demographics(age_series: pd.Series, gender_series: pd.Series, output_path: Path):
    """Side-by-side plot of age group and gender distribution."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Age groups bar chart
    age_order = ['<18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    age_data = age_series.reindex(age_order).dropna()
    bars = ax1.bar(age_data.index, age_data.values, color=COLORS['primary'], width=0.6)
    ax1.set_title('Customer Distribution by Age Group', pad=10)
    ax1.set_xlabel('Age Group', fontweight='bold')
    ax1.set_ylabel('Order Count', fontweight='bold')
    for bar in bars:
        ax1.annotate(f'{int(bar.get_height()):,}',
                     xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 3), textcoords="offset points",
                     ha='center', va='bottom', fontsize=8)

    # Gender breakdown donut chart
    colors = [COLORS['primary'], COLORS['secondary'], COLORS['tertiary']]
    wedges, texts, autotexts = ax2.pie(
        gender_series.values, labels=gender_series.index, autopct='%1.1f%%',
        startangle=90, colors=colors[:len(gender_series)],
        wedgeprops=dict(width=0.4, edgecolor='white')
    )
    for at in autotexts:
        at.set_color('white')
        at.set_weight('bold')
    ax2.set_title('Customer Distribution by Gender', pad=10)

    save_fig(fig, output_path)


def plot_top_products(top_products_df: pd.DataFrame, output_path: Path):
    """Horizontal bar chart for top products."""
    fig, ax = plt.subplots(figsize=(10, 6))
    y_pos = np.arange(len(top_products_df))
    bars = ax.barh(y_pos, top_products_df['total_units'], color=COLORS['primary'], align='center')
    ax.set_yticks(y_pos)
    labels = [f"{row['product_id']} ({row['category']})" for _, row in top_products_df.iterrows()]
    ax.set_yticklabels(labels)
    ax.invert_yaxis()  # top-down
    ax.set_xlabel('Total Units Sold', fontweight='bold')
    ax.set_title('Top 10 Best-Selling Products by Units Sold', pad=15)

    # Annotate with units + revenue
    for i, bar in enumerate(bars):
        rev = top_products_df.iloc[i]['total_revenue']
        units = top_products_df.iloc[i]['total_units']
        ax.annotate(f'{units:,} units (${rev:,.0f})',
                    xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(5, 0), textcoords="offset points",
                    ha='left', va='center', fontsize=8)

    # Adjust x limit to make room for text
    ax.set_xlim(0, top_products_df['total_units'].max() * 1.25)
    save_fig(fig, output_path)


def plot_category_revenue(cat_rev_series: pd.Series, output_path: Path):
    """Bar chart of revenue by category."""
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = COLORS['bar_colors'][:len(cat_rev_series)]
    bars = ax.bar(cat_rev_series.index, cat_rev_series.values, color=colors, width=0.6)
    ax.set_title('Total Revenue by Product Category', pad=15)
    ax.set_xlabel('Category', fontweight='bold')
    ax.set_ylabel('Revenue ($)', fontweight='bold')
    ax.yaxis.set_major_formatter('${x:,.0f}')
    plt.xticks(rotation=30, ha='right')

    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'${height:,.0f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=8)

    save_fig(fig, output_path)


def plot_correlation_heatmap(corr_df: pd.DataFrame, output_path: Path):
    """Heatmap showing correlation between numerical features."""
    fig, ax = plt.subplots(figsize=(10, 8))
    # Select most relevant subset of numeric features for cleaner presentation
    cols = [c for c in corr_df.columns if c not in ['year', 'month', 'quarter', 'day_of_week', 'week_of_year']]
    sub_corr = corr_df.loc[cols, cols]

    mask = np.triu(np.ones_like(sub_corr, dtype=bool))
    sns.heatmap(sub_corr, mask=mask, cmap='coolwarm', vmin=-1, vmax=1,
                annot=True, fmt='.2f', square=True, linewidths=0.5,
                cbar_kws={"shrink": 0.8, "label": "Pearson Correlation"}, ax=ax)
    ax.set_title('Correlation Matrix of Numerical Features', pad=15)
    save_fig(fig, output_path)


def plot_pareto(pareto_df: pd.DataFrame, output_path: Path):
    """Pareto chart: category revenue bars + cumulative percentage curve."""
    fig, ax1 = plt.subplots(figsize=(10, 5))

    # Bar chart for revenue
    ax1.bar(pareto_df['category'], pareto_df['revenue'], color=COLORS['primary'], width=0.5)
    ax1.set_xlabel('Category', fontweight='bold')
    ax1.set_ylabel('Revenue ($)', color=COLORS['primary'], fontweight='bold')
    ax1.yaxis.set_major_formatter('${x:,.0f}')
    plt.xticks(rotation=30, ha='right')

    # Line chart for cumulative %
    ax2 = ax1.twinx()
    ax2.plot(pareto_df['category'], pareto_df['cumulative_pct'], color=COLORS['secondary'],
             marker='D', linewidth=2, markersize=5)
    ax2.set_ylabel('Cumulative Revenue Share (%)', color=COLORS['secondary'], fontweight='bold')
    ax2.set_ylim(0, 105)
    ax2.axhline(80, color='gray', linestyle=':', label='80% Threshold')
    ax2.grid(False)

    # 80% line annotation
    ax2.annotate('80% Revenue Cutoff', xy=(len(pareto_df)-1, 80), xytext=(-10, 5),
                 textcoords="offset points", ha='right', fontsize=8, color='gray')

    plt.title('Pareto Analysis: Revenue Concentration by Category', pad=15)
    save_fig(fig, output_path)


def plot_weekday_performance(weekday_df: pd.DataFrame, output_path: Path):
    """Bar chart comparing revenue across days of the week."""
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = [COLORS['primary'] if day not in ['Saturday', 'Sunday'] else COLORS['secondary']
              for day in weekday_df.index]
    bars = ax.bar(weekday_df.index, weekday_df['revenue'], color=colors, width=0.6)
    ax.set_title('Revenue by Day of Week (Blue = Weekday, Orange = Weekend)', pad=15)
    ax.set_xlabel('Day of Week', fontweight='bold')
    ax.set_ylabel('Total Revenue ($)', fontweight='bold')
    ax.yaxis.set_major_formatter('${x:,.0f}')

    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'${height:,.0f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=8)

    save_fig(fig, output_path)
