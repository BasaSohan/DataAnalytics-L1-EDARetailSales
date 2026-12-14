"""
Shared fixtures for the retail EDA test suite.

Fixtures build small synthetic DataFrames with hand-computable values so
every assertion is a real, verifiable expectation — never a fabricated number.
"""
import numpy as np
import pandas as pd
import pytest


def _day_of_week(s: pd.Series) -> pd.Series:
    """Compat helper: pandas 3.x renamed Series.dt.dayofweek -> day_of_week."""
    dt = s.dt
    return dt.day_of_week if hasattr(dt, 'day_of_week') else dt.dayofweek


# Mirror data_loader.clean_data EXACTLY: right-closed 5-year bands, upper bound 100.
AGE_BINS = [0, 18, 25, 35, 45, 55, 65, 100]
AGE_LABELS = ['<18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+']


def make_age_group(ages: pd.Series) -> pd.Series:
    """Same binning as data_loader.clean_data (right-closed 5-year bands)."""
    return pd.cut(ages, bins=AGE_BINS, labels=AGE_LABELS, right=True)


@pytest.fixture
def clean_df() -> pd.DataFrame:
    """
    Minimal 'cleaned-style' DataFrame matching the schema produced by
    data_loader.clean_data(). All values are hand-chosen so expected outputs
    in the tests are independently computable.

    6 orders, 4 customers (C1 and C4 each place 2 -> repeat customers),
    3 categories. Dates chosen across four quarters and both weekend/weekday.

    Revenue = price * quantity * (1 - discount):
        O1 100*1*1.0=100   O2 100*2*0.9=180   O3 20*5*1.0=100
        O4 20*3*0.8=48     O5 10*4*1.0=40     O6 10*1*1.0=10    total 478
    # Age bins (right-closed, as in clean_data): 28->25-34, 30->25-34, 40->35-44, 45->45-54
    """
    rows = [
        # O1: Fri 2024-01-05 (Q1), weekday
        dict(order_id='O1', customer_id='C1', product_id='P1', category='Electronics',
             price=100.0, discount=0.0, quantity=1, returned='no', region='West',
             payment_method='Card', delivery_time_days=2, customer_age=30,
             customer_gender='Male', order_date='2024-01-05'),
        # O2: Sat 2024-01-06 (Q1), weekend
        dict(order_id='O2', customer_id='C1', product_id='P1', category='Electronics',
             price=100.0, discount=0.1, quantity=2, returned='no', region='West',
             payment_method='Card', delivery_time_days=1, customer_age=30,
             customer_gender='Male', order_date='2024-01-06'),
        # O3: Wed 2024-04-10 (Q2), weekday, returned
        dict(order_id='O3', customer_id='C2', product_id='P2', category='Toys',
             price=20.0, discount=0.0, quantity=5, returned='yes', region='East',
             payment_method='PayPal', delivery_time_days=4, customer_age=40,
             customer_gender='Female', order_date='2024-04-10'),
        # O4: Sat 2024-04-13 (Q2), weekend
        dict(order_id='O4', customer_id='C3', product_id='P2', category='Toys',
             price=20.0, discount=0.2, quantity=3, returned='no', region='East',
             payment_method='Card', delivery_time_days=3, customer_age=28,
             customer_gender='Female', order_date='2024-04-13'),
        # O5: Sat 2024-07-06 (Q3), weekend
        dict(order_id='O5', customer_id='C4', product_id='P3', category='Beauty',
             price=10.0, discount=0.0, quantity=4, returned='no', region='West',
             payment_method='Cash', delivery_time_days=1, customer_age=45,
             customer_gender='Male', order_date='2024-07-06'),
        # O6: Wed 2024-10-09 (Q4), weekday
        dict(order_id='O6', customer_id='C4', product_id='P3', category='Beauty',
             price=10.0, discount=0.0, quantity=1, returned='no', region='North',
             payment_method='Card', delivery_time_days=2, customer_age=45,
             customer_gender='Male', order_date='2024-10-09'),
    ]
    df = pd.DataFrame(rows)
    df['order_date'] = pd.to_datetime(df['order_date'])

    # Derived columns that clean_data() adds
    df['revenue'] = (df['price'] * df['quantity'] * (1 - df['discount'])).round(4)
    df['year'] = df['order_date'].dt.year
    df['month'] = df['order_date'].dt.month
    df['quarter'] = df['order_date'].dt.quarter
    df['day_of_week'] = _day_of_week(df['order_date'])
    df['day_name'] = df['order_date'].dt.day_name()
    df['is_weekend'] = df['day_of_week'].isin([5, 6])
    df['age_group'] = make_age_group(df['customer_age'])
    df['year_month'] = df['order_date'].dt.to_period('M').astype(str)
    return df


@pytest.fixture
def raw_df() -> pd.DataFrame:
    """
    Raw-style DataFrame mimicking what pandas.read_csv produces:
    numeric columns as float (with NaN), categoricals as object (with None),
    dates as strings, one duplicated order_id, inconsistent casing.
    """
    rows = [
        dict(order_id='O1', customer_id='C1', product_id='P1', category='Electronics',
             price=100.0, discount=0.0, quantity=1, payment_method='Card',
             order_date='2024-01-05', delivery_time_days=2, region='West',
             returned='No', total_amount=100.0, shipping_cost=5.0,
             profit_margin=30.0, customer_age=30, customer_gender='male'),
        # exact duplicate of O1 (same order_id)
        dict(order_id='O1', customer_id='C1', product_id='P1', category='Electronics',
             price=100.0, discount=0.0, quantity=1, payment_method='Card',
             order_date='2024-01-05', delivery_time_days=2, region='West',
             returned='No', total_amount=100.0, shipping_cost=5.0,
             profit_margin=30.0, customer_age=30, customer_gender='male'),
        dict(order_id='O2', customer_id='C2', product_id='P2', category='Toys',
             price=20.0, discount=0.0, quantity=5, payment_method='PayPal',
             order_date='2024-02-10', delivery_time_days=4, region='East',
             returned='Yes', total_amount=100.0, shipping_cost=0.0,
             profit_margin=10.0, customer_age=40, customer_gender='FEMALE'),
        # nulls to exercise imputation
        dict(order_id='O3', customer_id='C3', product_id='P3', category='Beauty',
             price=np.nan, discount=0.0, quantity=4, payment_method=None,
             order_date='2024-03-06', delivery_time_days=1, region=None,
             returned='No', total_amount=np.nan, shipping_cost=0.0,
             profit_margin=25.0, customer_age=np.nan, customer_gender=None),
    ]
    return pd.DataFrame(rows)
