import streamlit as st
import asyncio
import threading
import time
from datetime import datetime
from scraper import get_amazon_price
from storage import load_tracked_items, save_tracked_items, load_prices

st.set_page_config(page_title="Amazon Price Tracker", page_icon="📈", layout="wide")

# Ensure background checker runs only once
@st.cache_resource
def start_background_checker():
    def checker_loop():
        while True:
            # Sleep first or after. Let's do after to allow initial load.
            time.sleep(10) # wait a bit before starting the loop
            print("[Background] Starting periodic price check...")
            items = load_tracked_items()
            for i, item in enumerate(items):
                try:
                    product_input = item['product_input']
                    target_price = item.get('target_price')
                    
                    # Create a new event loop for this async call since we're in a thread
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(get_amazon_price(product_input, target_price))
                    loop.close()
                    
                    if result:
                        # Update last checked
                        items[i]['last_checked'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                except Exception as e:
                    print(f"[Background Error] Failed to check {item['product_input']}: {e}")
            
            save_tracked_items(items)
            # Sleep for random interval between 30 and 60 minutes
            # For demonstration purposes, we use a much shorter interval if needed, but per spec:
            # "Check every 30-60 minutes"
            # We'll do 30 minutes minimum here.
            time.sleep(1800)

    thread = threading.Thread(target=checker_loop, daemon=True)
    thread.start()
    return thread

# Start background thread
start_background_checker()

st.title("📈 Amazon Price Tracker")

# --- SIDEBAR ---
with st.sidebar:
    st.header("Add New Product")
    new_product_input = st.text_input("Product Name or URL")
    new_target_price = st.number_input("Target Price (Optional)", min_value=0.0, value=0.0, step=10.0)
    
    if st.button("Add Product", use_container_width=True):
        if new_product_input:
            with st.spinner("Fetching initial product details..."):
                target = new_target_price if new_target_price > 0 else None
                
                # Fetch price initially
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(get_amazon_price(new_product_input, target))
                loop.close()
                
                if result:
                    # Add to tracked_items.csv
                    items = load_tracked_items()
                    # check if already exists
                    if not any(i['product_input'] == new_product_input for i in items):
                        items.append({
                            'product_input': new_product_input,
                            'target_price': target,
                            'last_checked': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                        save_tracked_items(items)
                        st.success("Product added successfully!")
                        st.rerun()
                    else:
                        st.warning("Product is already being tracked.")
                else:
                    st.error("Failed to fetch product details.")
        else:
            st.error("Please enter a Product Name or URL.")

# --- MAIN DASHBOARD ---
tracked_items = load_tracked_items()
prices_data = load_prices()

if not tracked_items:
    st.info("No products tracked yet. Add one from the sidebar!")
else:
    # Display cards using st.columns
    cols = st.columns(3)
    
    for idx, item in enumerate(tracked_items):
        prod_input = item['product_input']
        
        # Find corresponding data in prices.json
        # The key in prices.json is either the URL or the input.
        # It's a bit tricky to map back if we only have the name input and the scraper found a URL,
        # but in scraper.py: product_id = product_url if is_url(product_input) else product_input
        prod_data = prices_data.get(prod_input)
        
        # If not found directly, maybe we can search by product_input in the values (not optimal but works for now)
        if not prod_data:
            # fallback: look for partial match in prices_data
            for k, v in prices_data.items():
                if v.get('name') == prod_input or v.get('url') == prod_input:
                    prod_data = v
                    break
                    
        with cols[idx % 3]:
            st.markdown(f"### {prod_data.get('name', prod_input)[:40]}..." if prod_data else f"### {prod_input[:40]}...")
            
            if prod_data and prod_data.get('image_url'):
                st.image(prod_data['image_url'], use_container_width=True)
            else:
                st.write("*(No Image Available)*")
                
            if prod_data:
                current_price = prod_data.get('current_price')
                original_price = prod_data.get('original_price')
                
                st.metric(
                    label="Current Price",
                    value=f"₹{current_price}" if current_price else "N/A",
                    delta=f"-{prod_data.get('discount')}" if prod_data.get('discount') else None,
                    delta_color="inverse"
                )
                
                if original_price:
                    st.write(f"**M.R.P:** ~~₹{original_price}~~")
                    
                st.caption(f"Last fetched: {prod_data.get('timestamp')}")
            else:
                st.warning("Data not fetched yet. Background checker will update this soon.")
                
            st.markdown("---")

# --- LIVE LOG ---
st.subheader("Live Log")
log_data = []
for item in tracked_items:
    log_data.append({
        "Product Input": item['product_input'],
        "Target Price": f"₹{item['target_price']}" if item.get('target_price') else "None",
        "Last Checked": item.get('last_checked', 'Never')
    })

if log_data:
    st.table(log_data)
else:
    st.write("No logs available.")
