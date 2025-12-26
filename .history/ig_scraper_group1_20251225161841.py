from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd
options = webdriver.ChromeOptions()
options.add_argument("user-data-dir=ig_profile")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def scrape_hashtag(tag, max_scrolls=15):
    driver.get(f"https://www.instagram.com/explore/tags/{tag}/")
    time.sleep(5)

    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)

    posts = driver.find_elements(By.XPATH, '//a[contains(@href,"/reel/")]')

    data = []
    for p in posts:
        link = p.get_attribute("href")
        driver.get(link)
        time.sleep(2)

        try:
            caption = driver.find_element(By.XPATH,'//div[@role="button"]/span').text
        except:
            caption = ""

        hashtags = " ".join([w for w in caption.split() if w.startswith("#")])

        data.append({
            "category": tag,
            "caption": caption,
            "hashtags": hashtags,
            "url": link
        })

        driver.back()
        time.sleep(2)

    return data

all_data = []
for tag in ["entertainment","travel","food"]:
    all_data += scrape_hashtag(tag)

pd.DataFrame(all_data).drop_duplicates().to_csv("group1_instagram_raw.csv", index=False)
driver.quit()
print("Saved group1_instagram_raw.csv")
