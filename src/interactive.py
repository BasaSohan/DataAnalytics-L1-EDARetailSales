"""
Interactive Plotly visualizers for HTML dashboard reporting.
"""
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def create_interactive_dashboard(df: pd.DataFrame, output_path: Path):
    """
    Generate an interactive Plotly HTML dashboard combining:
    - Monthly revenue trend with range slider
    - Category revenue & order volume breakdown
    - Customer demographics bubble chart
    - Return rate by payment method
    """
    # 1. Monthly revenue trend
    monthly = df.groupby('year_month').agg(
        revenue=('revenue', 'sum'),
        orders=('order_id', 'nunique'),
        aov=('revenue', lambda x: x.sum() / df.loc[x.index, 'order_id'].nunique())
    ).reset_index()
    monthly['year_month'] = monthly['year_month'].astype(str)

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Monthly Revenue ($) & Order Volume',
            'Revenue by Product Category',
            'Average Order Value by Customer Age & Gender',
            'Return Rate by Payment Method (%)'
        ),
        specs=[[{"secondary_y": True}, {}],
               [{}, {}]]
    )

    # Subplot 1: Monthly trend
    fig.add_trace(
        go.Scatter(x=monthly['year_month'], y=monthly['revenue'], name='Revenue',
                   line=dict(color='#2b5c8f', width=3)),
        row=1, col=1, secondary_y=False
    )
    fig.add_trace(
        go.Bar(x=monthly['year_month'], y=monthly['orders'], name='Orders',
               marker_color='#d95f02', opacity=0.4),
        row=1, col=1, secondary_y=True
    )

    # Subplot 2: Category revenue
    cat_rev = df.groupby('category')['revenue'].sum().sort_values(ascending=False).reset_index()
    fig.add_trace(
        go.Bar(x=cat_rev['category'], y=cat_rev['revenue'], name='Category Rev',
               marker_color='#417bb8', text=cat_rev['revenue'].apply(lambda x: f"${x:,.0f}"),
               textposition='auto'),
        row=1, col=2
    )

    # Subplot 3: Age & Gender AOV
    age_gender = df.groupby(['age_group', 'customer_gender'])['revenue'].mean().reset_index()
    for gender, color in zip(['Female', 'Male', 'Other'], ['#2b5c8f', '#d95f02', '#7570b3']):
        subset = age_gender[age_gender['customer_gender'] == gender]
        fig.add_trace(
            go.Scatter(x=subset['age_group'].astype(str), y=subset['revenue'],
                       mode='lines+markers', name=f'AOV ({gender})',
                       line=dict(color=color)),
            row=2, col=1
        )

    # Subplot 4: Return rate by payment method
    ret_pay = df.groupby('payment_method')['returned'].apply(lambda x: (x == 'yes').mean() * 100).reset_index()
    ret_pay.columns = ['payment_method', 'return_rate']
    fig.add_trace(
        go.Bar(x=ret_pay['payment_method'], y=ret_pay['return_rate'], name='Return Rate %',
               marker_color='#e7298a', text=ret_pay['return_rate'].apply(lambda x: f"{x:.1f}%"),
               textposition='auto'),
        row=2, col=2
    )

    fig.update_layout(
        title_text='Interactive Retail Sales Performance Dashboard',
        title_font_size=18,
        height=850,
        showlegend=False,
        template='plotly_white',
    )
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=1, secondary_y=False)
    fig.update_yaxes(title_text="Orders", row=1, col=1, secondary_y=True)
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=2)
    fig.update_yaxes(title_text="Avg Order ($)", row=2, col=1)
    fig.update_yaxes(title_text="Return Rate (%)", row=2, col=2)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(output_path)
    return fig
