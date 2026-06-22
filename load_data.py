"""
Run this script once to load the CSV data into MongoDB.
Usage: python load_data.py
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'realestate.settings')
django.setup()

import pandas as pd
from realestate_app.db import get_collection

CSV_PATH = os.path.join(os.path.dirname(__file__), 'data', 'world_real_estate_data.csv')

def load():
    collection = get_collection()
    collection.drop()

    df = pd.read_csv(CSV_PATH)
    df['price_usd'] = pd.to_numeric(df['price_usd'], errors='coerce')
    df['area_sqft'] = pd.to_numeric(df['area_sqft'], errors='coerce')

    records = df.to_dict(orient='records')
    collection.insert_many(records)
    print(f"Loaded {len(records)} records into MongoDB.")

if __name__ == '__main__':
    load()
