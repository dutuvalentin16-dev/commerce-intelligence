"""Real Chromium acceptance smoke test against the exported dashboard."""
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, expect

def main():
    server = ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory="demo"))
    Thread(target=server.serve_forever,daemon=True).start()
    artifacts=Path("artifacts")
    artifacts.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width,height,label in [(1440,1000,"desktop"),(390,844,"mobile")]:
                page=browser.new_page(viewport={"width":width,"height":height},color_scheme="light",accept_downloads=True)
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.route("https://fonts.googleapis.com/**",lambda route:route.abort())
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                expect(page.locator("#quality")).to_have_text("✓ Reconciled")
                expect(page.locator(".kpi")).to_have_count(5)
                for theme in ("light","dark"):
                    if theme=="dark":
                        page.locator("#theme").click()
                    expect(page.locator("html")).to_have_attribute("data-theme",theme)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                    page.screenshot(path=str(artifacts/f"{label}-{theme}.png"),full_page=True)
                page.locator('a[href="#marketing"]').click()
                expect(page.locator("#title")).to_have_text("Marketing intelligence")
                page.locator('[data-attribution="linear_cents"]').click()
                expect(page.locator('[data-attribution="linear_cents"]')).to_have_attribute("aria-pressed","true")
                with page.expect_download() as download:
                    page.locator("#export-marketing").click()
                assert download.value.suggested_filename=="marketing-attribution.csv"
                page.screenshot(path=str(artifacts/f"{label}-marketing.png"),full_page=True)
                page.locator('a[href="#quality"]').click()
                expect(page.locator(".check-row")).to_have_count(9)
                expect(page.locator(".check-row .fail")).to_have_count(0)
                page.locator('a[href="#acquisition"]').click()
                page.locator("#search").fill("Organic")
                expect(page.locator("#channel-rows tr")).to_have_count(1)
                page.locator('a[href="#overview"]').first.click()
                page.locator('[data-days="14"]').click()
                expect(page.locator('[data-days="14"]')).to_have_attribute("aria-pressed","true")
                assert not errors,errors
                page.close()
            browser.close()
    finally:
        server.shutdown()
if __name__=="__main__":
    main()
