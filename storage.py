import json
import os

import csv

DATA_DIR = "data"
PRICES_FILE = os.path.join(DATA_DIR, "prices.json")
TRACKED_FILE = os.path.join(DATA_DIR, "tracked_items.csv")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)


def load_prices():
    """Load price history from JSON file."""
    if os.path.exists(PRICES_FILE):
        with open(PRICES_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_prices(data):
    """Save price history to JSON file."""
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def load_tracked_items():
    """Load tracked items from CSV file."""
    items = []
    if os.path.exists(TRACKED_FILE):
        with open(TRACKED_FILE, "r", newline='', encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert target_price to float if it exists
                if row.get('target_price'):
                    try:
                        row['target_price'] = float(row['target_price'])
                    except ValueError:
                        row['target_price'] = None
                else:
                    row['target_price'] = None
                items.append(row)
    return items

def save_tracked_items(items):
    """Save tracked items to CSV file."""
    with open(TRACKED_FILE, "w", newline='', encoding="utf-8") as f:
        fieldnames = ['product_input', 'target_price', 'last_checked']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in items:
            writer.writerow(item)

