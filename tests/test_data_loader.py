"""Unit tests for data_loader.clean_data and related functions."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from data_loader import clean_data, check_data_quality, validate_schema, load_raw_data


def test_clean_data_removes_duplicate_order_ids(raw_df):
    """Duplicate O1 must be dropped -> 3 unique order_ids remain (O1,O2,O3)."""
    cleaned = clean_data(raw_df)
    assert cleaned['order_id'].nunique() == 3
    # O1 appears exactly once after de-dup
    assert (cleaned['order_id'] == 'O1').sum() == 1


def test_clean_data_imputes_numeric_nulls(raw_df):
    """O3 has null price/total_amount/customer_age -> median imputation, no nulls left."""
    cleaned = clean_data(raw_df)
    assert cleaned[['price', 'total_amount', 'customer_age']].notna().all().all()
    # price median of [100.0, 20.0] = 60.0 (O3 was the null one)
    assert cleaned.loc[cleaned['order_id'] == 'O3', 'price'].iloc[0] == 60.0


def test_clean_data_imputes_categorical_nulls(raw_df):
    """Null payment_method/region/gender -> mode or 'Unknown'."""
    cleaned = clean_data(raw_df)
    assert cleaned['payment_method'].notna().all()
    assert cleaned['customer_gender'].notna().all()


def test_clean_data_standardises_case(raw_df):
    """'male'/'FEMALE' -> title case; 'No'/'Yes' returned -> lowercase."""
    cleaned = clean_data(raw_df)
    assert set(cleaned['customer_gender']) == {'Male', 'Female'}
    assert set(cleaned['returned']) == {'no', 'yes'}


def test_clean_data_adds_derived_time_features(raw_df):
    cleaned = clean_data(raw_df)
    for col in ['year', 'month', 'quarter', 'day_name', 'is_weekend', 'age_group', 'revenue']:
        assert col in cleaned.columns, f'missing derived column {col}'
    assert cleaned['order_date'].dtype.kind == 'M'  # datetime
    # 2024-01-05 is a Friday -> day_of_week 4 -> not weekend
    assert bool(cleaned.loc[cleaned['order_id'] == 'O1', 'is_weekend'].iloc[0]) is False


def test_check_data_quality_counts(raw_df):
    q = check_data_quality(raw_df)
    assert q['total_rows'] == 4
    assert q['duplicate_rows'] >= 1  # full-row duplicate O1


def test_validate_schema_detects_missing_columns(raw_df):
    df = raw_df.drop(columns=['order_date'])
    valid, issues = validate_schema(df)
    assert valid is False
    assert any('order_date' in i for i in issues)


def test_load_raw_data_roundtrip(tmp_path, raw_df):
    """load_raw_data reads a CSV back with the right shape."""
    df = raw_df
    p = tmp_path / 'raw.csv'
    df.to_csv(p, index=False)
    loaded = load_raw_data(p)
    assert loaded.shape[0] == 4
    assert set(loaded.columns) == set(raw_df.columns)
