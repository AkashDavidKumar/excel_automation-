import asyncio
from playwright.async_api import async_playwright

async def dump_dom():
    url = "http://debug-marathon-alb-1798040122.ap-southeast-1.elb.amazonaws.com/admin.html"
    print(f"Connecting to {url}...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            await page.goto(url, timeout=30000)
            await page.wait_for_load_state("networkidle")
            content = await page.content()
            with open("dom_dump.html", "w", encoding="utf-8") as f:
                f.write(content)
            print("DOM dumped to dom_dump.html")
            
            # Also take a screenshot for visual confirmation
            await page.screenshot(path="debug_screenshot.png", full_page=True)
            print("Screenshot saved to debug_screenshot.png")
            
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(dump_dom())
