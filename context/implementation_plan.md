# Amazon Price Watcher

This project implements an automated price tracker for Amazon India. It takes either a product name or URL as input, extracts price details (Current Price, Original Price, Discount Percentage) using Playwright with stealth capabilities to bypass bot detection, and stores the history in `price_db.json`. It will periodically check prices at randomized intervals (30-60 minutes) and send notifications if the current price drops below a user-defined target threshold.

## Tech Stack
- **Node.js & TypeScript**
- **Playwright** with `playwright-extra` and `puppeteer-extra-plugin-stealth`
- **node-cron** for scheduling

## Application Structure
- `package.json`
- `src/index.ts` (Main entry point)
- `src/scraper.ts` (Playwright logic)
- `src/database.ts` (JSON database handling)
- `src/notifier.ts` (Console notification handling)
- `price_db.json` (Generated database)
