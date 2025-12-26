from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

def scrape_category(query, max_scrolls=20):
    url = f"https://www.youtube.com/results?search_query={query}+shorts"
    driver.get(url)
    time.sleep(3)

    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
        time.sleep(2)

    cards = driver.find_elements(By.XPATH, '//a[@id="video-title"]')

    data = []
    for c in cards:
        title = c.get_attribute("title")
        link = c.get_attribute("href")
        if "/shorts/" in link:
            data.append({
                "category": query,
                "hook_text": title,
                "url": link
            })
    return data

all_data = []
for cat in ["finance", "education", "lifestyle", "sports", "technology",'gaming']:
    all_data += scrape_category(cat)

pd.DataFrame(all_data).drop_duplicates().to_csv("group1_youtube_raw.csv", index=False)
driver.quit()
print("Saved group1_youtube_raw.csv")
