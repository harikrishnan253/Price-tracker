import random
import re
import time
from urllib.parse import urlparse
from plyer import notification

def clean_price(price_str):
    """Clean price string and convert to float."""
    if not price_str:
        return None
    cleaned = re.sub(r'[^\d.]', '', price_str)
    try:
        return float(cleaned)
    except ValueError:
        return None

def is_url(string):
    """Check if the input is a valid URL."""
    try:
        result = urlparse(string)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False

def random_sleep():
    """Sleep for a random interval between 5 and 15 seconds."""
    sleep_time = random.uniform(5, 15)
    print(f"[Bot Evasion] Sleeping for {sleep_time:.2f} seconds...")
    time.sleep(sleep_time)

def send_notification(title, message):
    """Send a cross-platform system notification."""
    try:
        notification.notify(
            title=title,
            message=message,
            app_name="Amazon Price Watcher",
            timeout=10
        )
        print(f"[Notification Sent] {title}: {message}")
    except Exception as e:
        print(f"[Notification Failed] {e}")
