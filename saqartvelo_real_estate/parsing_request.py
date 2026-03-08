import time
import random
import pandas as pd
import re
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from concurrent.futures import ThreadPoolExecutor
from selenium.common.exceptions import TimeoutException

PAGES_PER_CATEGORY = 50
BASE_URLS = [
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/iyideba?rooms=1",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/iyideba?rooms=2",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/iyideba?rooms=3",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/iyideba?rooms=4",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/qiravdeba?rooms=1",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/qiravdeba?rooms=2",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/qiravdeba?rooms=3",
    "https://home.ss.ge/ka/udzravi-qoneba/l/bina/qiravdeba?rooms=4"
]

def get_driver():
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--headless=new") 
    options.add_argument("--window-size=1920,1080")
    
    options.page_load_strategy = 'eager' 
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    driver.set_page_load_timeout(30) 
    
    return driver

def scrape_category(base_url):
    driver = get_driver()
    category_data = []
    
    # Translated Deal Types
    deal_type = "sale" if "iyideba" in base_url else "rent"
    try:
        rooms = base_url.split("rooms=")[1].split("&")[0]
    except:
        rooms = "N/A"
        
    print(f"🚀 THREAD STARTED: {deal_type.upper()} | Rooms: {rooms}")

    try:
        for page in range(1, PAGES_PER_CATEGORY + 1):
            page_url = f"{base_url}&page={page}"
            
            try:
                driver.get(page_url)
            except TimeoutException:
                print(f"⏳ Page {page} took too long to load! Stopping and parsing partial data...")
                driver.execute_script("window.stop();") 
            except Exception as e:
                print(f"❌ Connection error on page {page}. Skipping. Error: {e}")
                continue
            
            # ---------------------------
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/udzravi-qoneba/')]"))
                )
            except:
                print(f"⚠️ {deal_type} ({rooms} rooms): No listings found on page {page}. Category finished.")
                break 

            driver.execute_script("window.scrollBy(0, 1500);")
            time.sleep(2)

            soup = BeautifulSoup(driver.page_source, "lxml")
            links = soup.find_all("a", href=True)
            
            unique_urls = list(set([
                a['href'] for a in links 
                if "/udzravi-qoneba/" in a['href'] 
                and "/l/" not in a['href'] 
                and "?" not in a['href']
                and re.search(r'-\d+$', a['href']) 
            ]))
            
            if not unique_urls:
                break

            for href in unique_urls:
                a_tag = soup.find("a", href=href)
                if not a_tag: continue
                
                # Extract district from URL
                district_match = re.search(r'bina-(.*?)-\d+$', href)
                district = district_match.group(1).replace("-", " ").title() if district_match else "Unknown"
                
                card = a_tag
                for _ in range(5):
                    text = card.get_text(separator=" ", strip=True)
                    if ('$' in text or '₾' in text) and 'მ²' in text:
                        break
                    if card.parent and card.parent.name != 'body':
                        card = card.parent
                
                raw_text = card.get_text(separator=" ", strip=True)
                
                # Price extraction
                price_match = re.search(r'([\d\s,]+)\s*([$₾])', raw_text)
                price = f"{price_match.group(1).strip()} {price_match.group(2)}" if price_match else "N/A"
                
                # Area extraction
                area_match = re.search(r'([\d\.]+)\s*მ²', raw_text)
                area = f"{area_match.group(1)} m²" if area_match else "N/A"
                
                # Appending data with English keys
                category_data.append({
                    "Deal Type": deal_type,
                    "Rooms": rooms,
                    "District": district,
                    "Price": price,
                    "Area": area,
                    "Link": f"https://home.ss.ge{href}"
                })
            
            print(f"✅ {deal_type} ({rooms} rooms) | Page {page} ready. Collected: {len(category_data)}")
            time.sleep(random.uniform(2, 4))

    finally:
        driver.quit()

    return category_data

if __name__ == "__main__":
    print("Initializing multi-threaded scraper...")
    all_final_data = []
    
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = executor.map(scrape_category, BASE_URLS)
        
        for category_result in results:
            all_final_data.extend(category_result)

    if all_final_data:
        final_df = pd.DataFrame(all_final_data)
        final_df.to_csv("saqartvelo_rent_and_sales.csv", index=False, encoding='utf-8-sig')
        print(f"\n🎉 DONE! Collected {len(final_df)} listings using multi-threading.")
    else:
        print("❌ No data collected.")