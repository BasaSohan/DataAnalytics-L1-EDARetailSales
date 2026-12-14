"""
Fetch the raw dataset from its public source.

Usage:
    python src/fetch_data.py

The script writes to data/raw/retail_sales_raw.csv.
No credentials required — the dataset is publicly accessible on HuggingFace.
"""
import logging
import urllib.request
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.settings import RAW_DATA, DATASET

logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
logger = logging.getLogger(__name__)

def fetch() -> Path:
    url = ('https://huggingface.co/datasets/'
           'isabellajimenez/ecommerce-sales-data/raw/main/ecommerce_sales_34500.csv')
    RAW_DATA.parent.mkdir(parents=True, exist_ok=True)
    logger.info('Downloading %s ...', url)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r, open(RAW_DATA, 'wb') as f:
        f.write(r.read())
    logger.info('Saved %s (%.1f MB)', RAW_DATA, RAW_DATA.stat().st_size / 1024**2)
    return RAW_DATA

if __name__ == '__main__':
    p = fetch()
    print(f'Raw data at: {p}')
