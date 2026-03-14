import time
import os
from playwright.sync_api import sync_playwright

# Configuration
CONTACT_NAME = "Aasthaa"
MESSAGE = "Hii"
COUNT = 10
# Using a directory for persistent data is more reliable for WhatsApp
USER_DATA_DIR = os.path.join(os.getcwd(), "whatsapp_data")

def run():
    with sync_playwright() as p:
        # Launch persistent context
        # This keeps cookies, local storage, etc. in 'whatsapp_data' directory
        print("Launching browser with persistent session...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False,
            args=["--start-maximized"]
        )
        
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://web.whatsapp.com")

        print("Waiting for WhatsApp Web to load...")
        
        # Check if we are logged in or need to scan QR
        try:
            # Selector for the main interface (Search box or side pane)
            page.wait_for_selector('div[contenteditable="true"][data-tab="3"]', timeout=120000)
            print("Detected logged-in state.")
        except Exception:
            print("Main interface not detected. Please scan the QR code if visible.")
            page.wait_for_selector('div[contenteditable="true"][data-tab="3"]', timeout=300000)
            print("Logged in successfully after QR scan.")

        # Wait for the interface to settle
        time.sleep(2)

        print(f"Searching for contact: {CONTACT_NAME}")
        # Selecting the search box more reliably using data-tab or aria-label
        search_box = page.locator('div[contenteditable="true"][data-tab="3"]')
        search_box.click()
        search_box.fill("") # Clear
        
        # Type specifically to trigger search results dropdown
        page.keyboard.type(CONTACT_NAME, delay=100)
        time.sleep(1.5) # Wait for results to appear
        
        # Press Enter to select the first result
        page.keyboard.press("Enter")
        
        print("Waiting for chat to open...")
        # Try multiple common selectors for the message box
        message_box_selectors = [
            'footer div[contenteditable="true"]',
            'div[title="Type a message"]',
            'div[data-tab="10"]' # Message input tab
        ]
        
        message_box = None
        for selector in message_box_selectors:
            try:
                message_box = page.locator(selector).first
                message_box.wait_for(state="visible", timeout=5000)
                if message_box:
                    break
            except:
                continue

        if not message_box:
            print("Error: Could not find the message input box. Trying an alternative click...")
            # Fallback: Click the search result explicitly if Enter didn't work
            page.locator(f'span[title="{CONTACT_NAME}"]').first.click()
            time.sleep(1)
            message_box = page.locator('footer div[contenteditable="true"]').first
            message_box.wait_for(state="visible", timeout=5000)

        print(f"Sending '{MESSAGE}' {COUNT} times...")
        for i in range(COUNT):
            message_box.fill(MESSAGE)
            message_box.press("Enter")
            print(f"Sent message {i+1}/{COUNT}")
            time.sleep(0.1)

        print("Successfully sent all messages.")
        time.sleep(3) 
        context.close()

if __name__ == "__main__":
    if not os.path.exists(USER_DATA_DIR):
        os.makedirs(USER_DATA_DIR)
    run()
