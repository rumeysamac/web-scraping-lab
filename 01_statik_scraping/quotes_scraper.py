import os
import json
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd

def scrape_quotes():
    base_url = "https://quotes.toscrape.com"
    current_page_url = "/page/1/"
    all_quotes = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print("--- Statik Web Kazıma Başlatıldı ---")

    while current_page_url:
        full_url = base_url + current_page_url
        print(f"Taranıyor: {full_url}")

        try:
            response = requests.get(full_url, headers=headers)
            if response.status_code != 200:
                print(f"Hata: {response.status_code} kodu alındı.")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            quote_elements = soup.find_all("div", class_="quote")

            for quote in quote_elements:
                text = quote.find("span", class_="text").get_text(strip=True)
                author = quote.find("small", class_="author").get_text(strip=True)
                tags = [tag.get_text(strip=True) for tag in quote.find_all("a", class_="tag")]

                all_quotes.append({
                    "quote": text,
                    "author": author,
                    "tags": tags
                })

            next_button = soup.find("li", class_="next")
            if next_button:
                current_page_url = next_button.find("a")["href"]
                time.sleep(1)
            else:
                current_page_url = None
        except Exception as e:
            print(f"Bağlantı hatası: {e}")
            break

    print(f"\nToplam {len(all_quotes)} adet alıntı çekildi.")
    return all_quotes

def save_data(data):
    # Dosyaları 01_statik_scraping klasörünün içine kaydet
    json_path = os.path.join("01_statik_scraping", "quotes_data.json")
    csv_path = os.path.join("01_statik_scraping", "quotes_data.csv")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"-> Veriler JSON olarak kaydedildi: {json_path}")

    df = pd.DataFrame(data)
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"-> Veriler CSV olarak kaydedildi: {csv_path}")

if __name__ == "__main__":
    quotes_data = scrape_quotes()
    if quotes_data:
        save_data(quotes_data)