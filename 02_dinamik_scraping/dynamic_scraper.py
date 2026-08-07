import asyncio
import csv
import json
import os
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        print("Sayfaya gidiliyor...")
        await page.goto("https://quotes.toscrape.com/js/")
        await page.wait_for_selector(".quote")
        
        quotes = await page.query_selector_all(".quote")
        
        scraped_data = []
        for quote in quotes:
            text_el = await quote.query_selector(".text")
            author_el = await quote.query_selector(".author")
            
            text = await text_el.inner_text() if text_el else ""
            author = await author_el.inner_text() if author_el else ""
            
            scraped_data.append({"quote": text, "author": author})
            
        await browser.close()

    # Klasör yolunu belirleme
    output_dir = os.path.dirname(__file__)

    # JSON kaydetme
    json_path = os.path.join(output_dir, "quotes_dynamic.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(scraped_data, f, ensure_ascii=False, indent=4)

    # CSV kaydetme
    csv_path = os.path.join(output_dir, "quotes_dynamic.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["quote", "author"])
        writer.writeheader()
        writer.writerows(scraped_data)

    print(f"\n{len(scraped_data)} adet veri çekildi ve kaydedildi!")

if __name__ == "__main__":
    asyncio.run(main())