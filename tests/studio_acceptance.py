"""Run against a reachable preview: CARTAPRESS_URL=https://... python tests/studio_acceptance.py."""
import asyncio, os, io, json, zipfile, struct
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width":390,"height":844}, accept_downloads=True)
        await page.goto(os.environ["CARTAPRESS_URL"], wait_until="domcontentloaded")
        await page.get_by_label("RESTAURANT NAME").fill("Fictional QA Cafe")
        await page.locator("textarea").fill("MAINS\nQA Soup | Seasonal vegetables | 12.50\nQA Salad | Greens | 9.75")
        async with page.expect_download(timeout=60000) as event:
            await page.get_by_role("button",name="Download production package").click()
        download = await event.value
        with zipfile.ZipFile(await download.path()) as z:
            names=z.namelist()
            assert z.read("pdf/print-proof.pdf").startswith(b"%PDF-")
            svg=z.read(next(n for n in names if n.endswith(".svg"))).decode()
            assert "QA Soup" in svg and "12.50" in svg
            png=z.read(next(n for n in names if n.endswith(".png")))
            assert png[:8]==b"\x89PNG\r\n\x1a\n"
            assert struct.unpack(">II",png[16:24])==(2550,3300)
            items=json.loads(z.read("menu-items.json"))
            assert "QA Soup" in json.dumps(items)
            assert "QA Salad" in json.dumps(items)
            assert "QA Soup" in z.read("digital/mobile-menu.html").decode()
        await browser.close()
        print("PASS: manual menu, SVG text, PDF signature, PNG dimensions, JSON and HTML")
if __name__=="__main__":
    asyncio.run(main())
