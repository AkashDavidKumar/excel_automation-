import asyncio
from playwright.async_api import async_playwright

async def dump_participants():
    url = "http://debug-marathon-alb-1798040122.ap-southeast-1.elb.amazonaws.com/admin.html"
    print(f"Connecting to {url}...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            await page.goto(url)
            print("Logging in...")
            await page.fill("#admin-username", "admin")
            await page.fill("#admin-password", "admin123")
            await page.click("#login-form button[type='submit']")
            await page.wait_for_selector(".admin-sidebar", timeout=10000)
            
            print("Switching to Participants tab...")
            # Click the second menu item (Participants)
            await page.locator(".menu-item:has-text('Participants')").click()
            await asyncio.sleep(2)
            
            print("Looking for Add Participant button...")
            # Based on user screenshot, it's a blue button
            # Let's find all buttons and print their text
            buttons = await page.query_selector_all("button")
            for btn in buttons:
                text = await btn.inner_text()
                print(f"Button found: {text}")
                if "Add Participant" in text:
                    print(f"Clicking Add Participant...")
                    await btn.click()
                    break
            
            await asyncio.sleep(2)
            print("Dumping modal content...")
            content = await page.content()
            with open("participants_modal.html", "w", encoding="utf-8") as f:
                f.write(content)
            
            await page.screenshot(path="participants_view.png")
            print("View saved to participants_view.png")
            
        except Exception as e:
            print(f"Error: {e}")
            # Even on error, dump what we have
            content = await page.content()
            with open("error_dump.html", "w", encoding="utf-8") as f:
                f.write(content)
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(dump_participants())
