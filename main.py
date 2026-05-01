import asyncio
from scraper import get_amazon_price

async def main():
    print("Welcome to Amazon Price Watcher (Python Edition)")
    
    product_input = input("Enter Amazon Product Name or URL: ")
    
    target_str = input("Enter Target Price (optional, press Enter to skip): ")
    target_price = None
    if target_str.strip():
        try:
            target_price = float(target_str)
        except ValueError:
            print("Invalid target price. Ignoring.")
            
    print("\nStarting price extraction process...")
    await get_amazon_price(product_input, target_price)

if __name__ == "__main__":
    asyncio.run(main())
