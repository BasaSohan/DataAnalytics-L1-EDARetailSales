"""
Central configuration for the retail sales EDA project.

Single source of truth for paths, seeds, and dataset metadata.
Import this from other modules rather than hardcoding values.
"""
from pathlib import Path

# --- Paths (relative to project root) ---
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / 'data' / 'raw' / 'retail_sales_raw.csv'
PROCESSED_DATA = PROJECT_ROOT / 'data' / 'processed' / 'retail_sales_clean.parquet'
FIGURES_DIR = PROJECT_ROOT / 'outputs' / 'figures'
REPORTS_DIR = PROJECT_ROOT / 'outputs' / 'reports'

# --- Reproducibility ---
RANDOM_SEED = 42

# --- Dataset provenance ---
DATASET = {
    'name': 'ecommerce-sales-data',
    'source': 'https://huggingface.co/datasets/isabellajimenez/ecommerce-sales-data',
    'file': 'ecommerce_sales_34500.csv',
    'rows': 34500,
    'license': 'Open community dataset published on HuggingFace (no restrictive license declared); '
               'review before commercial redistribution.',
    'notes': 'Synthetic e-commerce order data. Contains order_date, customer_id, customer_age, '
             'customer_gender, category, quantity, price, discount, and total_amount. '
             'No real PII — customer IDs are synthetic codes.',
}

# --- Cleaning policy (documented decisions) ---
MISSING_NUMERIC_STRATEGY = 'median'   # price, quantity, discount, total_amount, ...
MISSING_CATEGORICAL_STRATEGY = 'mode'  # category, payment_method, region, returned
DEDUPE_KEY = 'order_id'
