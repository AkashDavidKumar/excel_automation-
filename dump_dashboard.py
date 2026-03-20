import asyncio
from playwright.async_api import async_playwright

async def dump_dashboard():
    url = "http://debug-marathon-alb-1798040122.ap-southeast-1.elb.amazonaws.com/admin.html"
    print(f"Connecting to {url}...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            await page.goto(url)
            
            # 1. Login
            print("Logging in...")
            await page.fill("#admin-username", "admin")
            await page.fill("#admin-password", "admin123") # Standard default or what I saw in screenshot
            await page.click("#login-form button[type='submit']")
            
            # Wait for dashboard
            await page.wait_for_selector("#admin-dashboard", state="visible", timeout=10000)
            print("Login successful.")
            
            # 2. Click Participants
            print("Navigating to Participants...")
            await page.click("text=Participants")
            await asyncio.sleep(2) # Wait for table to load
            
            # 3. Dump Content
            content = await page.content()
            with open("dashboard_dump.html", "w", encoding="utf-8") as f:
                f.write(content)
            print("Dashboard DOM dumped to dashboard_dump.html")
            
            # 4. Click Add Participant to see modal
            print("Opening Add Participant Modal...")
            await page.click("text=Add Participant")
            await asyncio.sleep(1)
            
            # Dump Modal Content
            modal_content = await page.content()
            with open("modal_dump.html", "w", encoding="utf-8") as f:
                f.write(modal_content)
            print("Modal DOM dumped to modal_dump.html")
            
            await page.screenshot(path="modal_screenshot.png")
            print("Screenshot saved to modal_screenshot.png")
            
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(dump_dashboard())
