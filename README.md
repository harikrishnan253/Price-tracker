# Amazon Price Watcher

A production-grade Python Price Tracker for Amazon India, built with Playwright and Streamlit.

## Features
- **Streamlit Web Dashboard:** Interactive UI to track and monitor your products.
- **Playwright Stealth:** Bypasses bot detection using user-agent rotation and headless browser evasions.
- **Persistent Storage:** Tracks product history and updates in local JSON and CSV files.
- **Background Checks:** Automatically monitors price changes and triggers system notifications via `plyer` if a drop occurs.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   ```

2. Run the application:
   ```bash
   python -m streamlit run app.py
   ```
