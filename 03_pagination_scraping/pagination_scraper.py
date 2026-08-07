import asyncio
import csv
import json
import os
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        url = "https://quotes.toscrape.com/js/"
        print(f"Başlangıç sayfasına gidiliyor: {url}")
        await page.goto(url)
        
        all_quotes = []
        page_num = 1
        
        while True:
            print(f"--- Sayfa {page_num} işleniyor ---")
            await page.wait_for_selector(".quote")
            
            quotes = await page.query_selector_all(".quote")
            for quote in quotes:
                text_el = await quote.query_selector(".text")
                author_el = await quote.query_selector(".author")
                
                text = await text_el.inner_text() if text_el else ""
                author = await author_el.inner_text() if author_el else ""
                
                all_quotes.append({"quote": text, "author": author})
            
            # Next (Sonraki) butonunu kontrol et
            next_button = await page.query_selector("li.next > a")
            if next_button and await next_button.is_visible():
                page_num += 1
                await next_button.click()
                await page.wait_for_timeout(1000)  # Sayfa geçişi için kısa bekleme
            else:
                print("Son sayfaya ulaşıldı, kazıma tamamlandı.")
                break
                
        await browser.close()

    # Verileri Kaydetme
    output_dir = os.path.dirname(__file__)

    # JSON kaydet
    json_path = os.path.join(output_dir, "all_quotes.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_quotes, f, ensure_ascii=False, indent=4)

    # CSV kaydet
    csv_path = os.path.join(output_dir, "all_quotes.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["quote", "author"])
        writer.writeheader()
        writer.writerows(all_quotes)

    print(f"\nToplam {len(all_quotes)} adet veri tüm sayfalardan toplanıp kaydedildi!")

if __name__ == "__main__":
    asyncio.run(main())