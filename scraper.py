from datetime import datetime
from fake_useragent import UserAgent
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

from utils import is_url, random_sleep, clean_price, send_notification
from storage import load_prices, save_prices

async def get_amazon_price(product_input, target_price=None):
    """Main function to get Amazon price for a URL or keyword."""
    prices_data = load_prices()
    
    # Initialize fake user agent
    ua = UserAgent(browsers=['chrome', 'edge'], os=['windows', 'mac'])
    user_agent = ua.random
    
    print(f"Using User-Agent: {user_agent}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        
        context = await browser.new_context(
            user_agent=user_agent,
            viewport={'width': 1920, 'height': 1080},
            java_script_enabled=True
        )
        
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)

        # Step 1: Determine if input is URL or Keyword
        if is_url(product_input):
            product_url = product_input
            print(f"Direct URL provided. Navigating to: {product_url}")
            await page.goto(product_url, wait_until="domcontentloaded")
            random_sleep()
        else:
            print(f"Keyword provided: '{product_input}'. Searching Amazon.in...")
            search_url = f"https://www.amazon.in/s?k={product_input.replace(' ', '+')}"
            await page.goto(search_url, wait_until="domcontentloaded")
            random_sleep()
            
            print("Looking for the first product result...")
            try:
                first_product_link = await page.locator(".a-link-normal.s-underline-text.s-underline-link-text.s-link-style.a-text-normal").first.get_attribute("href", timeout=10000)
            except Exception as e:
                print(f"Error finding product link: {e}")
                first_product_link = None
            
            if not first_product_link:
                print("Could not find any products.")
                await browser.close()
                return None
                
            if not first_product_link.startswith("http"):
                product_url = f"https://www.amazon.in{first_product_link}"
            else:
                product_url = first_product_link
                
            print(f"Found product URL: {product_url}")
            await page.goto(product_url, wait_until="domcontentloaded")
            random_sleep()

        # Step 2: Extract details
        print("Extracting price details...")
        
        # Product Name
        try:
            product_name = await page.locator("#productTitle").text_content(timeout=5000)
            product_name = product_name.strip() if product_name else product_input
        except Exception:
            product_name = product_input

        # Current Price (.a-price-whole)
        current_price_val = None
        try:
            current_price_text = await page.locator(".a-price-whole").first.text_content(timeout=5000)
            current_price_val = clean_price(current_price_text)
        except Exception as e:
            print(f"Could not find current price: {e}")

        # Original Price (.a-price.a-text-price[data-a-strike='true'] .a-offscreen)
        original_price_val = None
        try:
            original_price_text = await page.locator(".a-price.a-text-price[data-a-strike='true'] .a-offscreen").first.text_content(timeout=5000)
            original_price_val = clean_price(original_price_text)
        except Exception:
            pass
            
        # Discount Percentage (.savingsPercentage)
        discount_val = None
        try:
            discount_text = await page.locator(".savingsPercentage").first.text_content(timeout=5000)
            discount_val = discount_text.strip()
        except Exception:
            pass

        # Image URL (#landingImage)
        image_url = None
        try:
            image_url = await page.locator("#landingImage").first.get_attribute("src", timeout=5000)
        except Exception:
            try:
                image_url = await page.locator("img#imgBlkFront").first.get_attribute("src", timeout=5000)
            except Exception:
                pass

        await browser.close()

        if current_price_val is None:
            print("Failed to extract current price. Amazon might be blocking the request.")
            return None

        print(f"\n--- Extracted Data ---")
        print(f"Product: {product_name[:50]}...")
        print(f"Current Price: Rs.{current_price_val}")
        print(f"Original Price: {f'Rs.{original_price_val}' if original_price_val else 'N/A'}")
        print(f"Discount: {discount_val if discount_val else 'N/A'}")
        print(f"Image: {image_url}")
        print(f"----------------------\n")


        # Step 3: State Management & Notifications
        product_id = product_url if is_url(product_input) else product_input
        
        last_price = None
        if product_id in prices_data:
            last_price = prices_data[product_id].get("current_price")

        # Notify only if price decreased
        if last_price is not None and current_price_val < last_price:
            msg = f"Price dropped from ₹{last_price} to ₹{current_price_val}!"
            send_notification("Price Drop Alert!", msg)
        elif target_price is not None and current_price_val <= target_price:
            msg = f"Price is now ₹{current_price_val}, meeting your target of ₹{target_price}!"
            send_notification("Target Price Reached!", msg)
        else:
            print("No significant price drop detected.")

        # Update State
        prices_data[product_id] = {
            "name": product_name,
            "url": product_url,
            "current_price": current_price_val,
            "original_price": original_price_val,
            "discount": discount_val,
            "image_url": image_url,
            "timestamp": datetime.now().isoformat()
        }
        save_prices(prices_data)

        
        return prices_data[product_id]
