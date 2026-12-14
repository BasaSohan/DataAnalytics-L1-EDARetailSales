"""
Data loading and validation module for retail sales EDA.
"""
from pathlib import Path
from typing import Tuple
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


EXPECTED_COLUMNS = [
    'order_id', 'customer_id', 'product_id', 'category', 'price', 'discount',
    'quantity', 'payment_method', 'order_date', 'delivery_time_days', 'region',
    'returned', 'total_amount', 'shipping_cost', 'profit_margin', 'customer_age',
    'customer_gender'
]


def load_raw_data(filepath: Path) -> pd.DataFrame:
    """
    Load raw retail sales CSV into a DataFrame.

    Args:
        filepath: Path to the raw CSV file.

    Returns:
        DataFrame with raw data.
    """
    logger.info(f"Loading raw data from {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df):,} rows, {len(df.columns)} columns")
    return df


def validate_schema(df: pd.DataFrame) -> Tuple[bool, list]:
    """
    Validate that DataFrame has expected columns and basic types.

    Args:
        df: DataFrame to validate.

    Returns:
        Tuple of (is_valid, list_of_issues).
    """
    issues = []
    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        issues.append(f"Missing columns: {sorted(missing)}")
    extra = set(df.columns) - set(EXPECTED_COLUMNS)
    if extra:
        issues.append(f"Unexpected columns: {sorted(extra)}")

    # Check order_date can be parsed
    if 'order_date' in df.columns:
        try:
            pd.to_datetime(df['order_date'], errors='raise')
        except Exception as e:
            issues.append(f"order_date parse error: {e}")

    is_valid = len(issues) == 0
    if is_valid:
        logger.info("Schema validation passed")
    else:
        logger.warning(f"Schema validation issues: {issues}")
    return is_valid, issues


def check_data_quality(df: pd.DataFrame) -> dict:
    """
    Generate a data quality report.

    Args:
        df: DataFrame to profile.

    Returns:
        Dictionary with quality metrics.
    """
    report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'null_counts': df.isnull().sum().to_dict(),
        'duplicate_rows': int(df.duplicated().sum()),
        'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
        'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024**2, 2),
    }
    logger.info(f"Data quality: {report['total_rows']:,} rows, {report['duplicate_rows']} duplicates, "
                f"{sum(report['null_counts'].values())} total nulls")
    return report


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply cleaning transformations to produce analysis-ready data.

    Steps:
    - Parse dates
    - Remove duplicate orders
    - Handle missing values
    - Ensure correct dtypes
    - Add derived columns (year, month, quarter, day_of_week, is_weekend)
    - Derive revenue if needed (quantity * price * (1-discount))
    """
    df = df.copy()
    logger.info("Starting data cleaning...")

    # Parse dates
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

    # Remove rows with invalid dates
    invalid_dates = df['order_date'].isna().sum()
    if invalid_dates:
        logger.warning(f"Dropping {invalid_dates} rows with invalid dates")
        df = df.dropna(subset=['order_date'])

    # Remove duplicate orders (by order_id)
    dupes_before = df.duplicated(subset=['order_id']).sum()
    if dupes_before:
        logger.warning(f"Removing {dupes_before} duplicate order_ids")
        df = df.drop_duplicates(subset=['order_id'], keep='first')

    # Handle missing numeric values
    numeric_cols = ['price', 'discount', 'quantity', 'total_amount',
                    'shipping_cost', 'profit_margin', 'delivery_time_days']
    for col in numeric_cols:
        if col in df.columns:
            nulls = df[col].isna().sum()
            if nulls:
                median_val = df[col].median()
                logger.warning(f"Imputing {nulls} nulls in {col} with median={median_val}")
                df[col] = df[col].fillna(median_val)

    # Handle missing categorical
    cat_cols = ['category', 'payment_method', 'region', 'returned', 'customer_gender']
    for col in cat_cols:
        if col in df.columns:
            nulls = df[col].isna().sum()
            if nulls:
                mode_val = df[col].mode()[0] if not df[col].mode().empty else 'Unknown'
                logger.warning(f"Imputing {nulls} nulls in {col} with mode='{mode_val}'")
                df[col] = df[col].fillna(mode_val)

    # customer_age: impute with median
    if 'customer_age' in df.columns:
        nulls = df['customer_age'].isna().sum()
        if nulls:
            median_age = df['customer_age'].median()
            logger.warning(f"Imputing {nulls} nulls in customer_age with median={median_age}")
            df['customer_age'] = df['customer_age'].fillna(median_age)

    # Ensure correct dtypes
    df['quantity'] = df['quantity'].astype(int)
    df['customer_age'] = df['customer_age'].astype(int)
    df['discount'] = df['discount'].astype(float)
    df['price'] = df['price'].astype(float)
    df['total_amount'] = df['total_amount'].astype(float)
    df['returned'] = df['returned'].astype(str).str.strip().str.lower()
    df['customer_gender'] = df['customer_gender'].astype(str).str.strip().str.title()

    # Derive revenue: if total_amount seems like revenue, use it; else compute
    # We'll add a 'revenue' column = total_amount (includes discounts, shipping, etc.)
    df['revenue'] = df['total_amount'].astype(float)

    # Time-based features
    df['year'] = df['order_date'].dt.year
    df['month'] = df['order_date'].dt.month
    df['quarter'] = df['order_date'].dt.quarter
    _dt = df['order_date'].dt
    _dow_attr = 'day_of_week' if hasattr(_dt, 'day_of_week') else 'dayofweek'
    df['day_of_week'] = getattr(_dt, _dow_attr)  # 0=Mon (pandas 3.x renamed this attr)
    df['day_name'] = df['order_date'].dt.day_name()
    df['is_weekend'] = df['day_of_week'].isin([5, 6])  # Sat=5, Sun=6
    df['week_of_year'] = df['order_date'].dt.isocalendar().week
    df['year_month'] = df['order_date'].dt.to_period('M')

    # Age groups
    bins = [0, 18, 25, 35, 45, 55, 65, 100]
    labels = ['<18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    df['age_group'] = pd.cut(df['customer_age'], bins=bins, labels=labels, right=True)

    logger.info(f"Cleaning complete. Final shape: {df.shape}")
    return df


def save_processed(df: pd.DataFrame, filepath: Path) -> None:
    """Save cleaned DataFrame to parquet for fast reload."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(filepath, index=False)
    logger.info(f"Saved processed data to {filepath} ({filepath.stat().st_size / 1024**2:.1f} MB)")


def load_processed(filepath: Path) -> pd.DataFrame:
    """Load processed parquet."""
    logger.info(f"Loading processed data from {filepath}")
    return pd.read_parquet(filepath)


if __name__ == '__main__':
    # Quick test
    raw_path = Path('data/raw/retail_sales_raw.csv')
    df_raw = load_raw_data(raw_path)
    valid, issues = validate_schema(df_raw)
    quality = check_data_quality(df_raw)
    print(f"Valid: {valid}, Issues: {issues}")
    print(f"Quality: {quality}")
    df_clean = clean_data(df_raw)
    save_processed(df_clean, Path('data/processed/retail_sales_clean.parquet'))
