# Technical Specification: Amazon Price Watcher

## Project Scope
**Target**: Amazon (India based on URL).
**Input**: User provides a Product Name or URL.
**Action**: Extract "Current Price," "Original Price," and "Discount Percentage."
**Threshold**: Trigger notification if Current_Price < Target_Price.

## Logic Flow
**Search Phase**: If a name is given, the agent must search Amazon and pick the first "Prime" or "Highly Rated" result.
**Scraping Phase**: Use Playwright with stealth plugins to bypass "Are you a human?" captchas.
**Data Persistence**: Maintain a `price_db.json` to track price history over time.
**Frequency**: Check every 30–60 minutes (randomized to prevent IP block).
