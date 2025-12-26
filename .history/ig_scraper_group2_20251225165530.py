from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd

# Instagram credentials
INSTAGRAM_USERNAME = "intern.devishi@gmail.com"
INSTAGRAM_PASSWORD = "data@base123"

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def login_instagram():
    """Login to Instagram with provided credentials"""
    driver.get("https://www.instagram.com/accounts/login/")
    time.sleep(4)
    
    try:
        # Enter email/username
        email_input = driver.find_element(By.NAME, "username")
        email_input.send_keys(INSTAGRAM_USERNAME)
        time.sleep(1)
        
        # Enter password
        password_input = driver.find_element(By.NAME, "password")
        password_input.send_keys(INSTAGRAM_PASSWORD)
        time.sleep(1)
        
        # Click login button - using different selector
        login_button = driver.find_element(By.XPATH, "//button[contains(., 'Log in')]")
        login_button.click()
        time.sleep(5)
        
        print("✓ Successfully logged in to Instagram")
    except Exception as e:
        print(f"✗ Login failed: {e}")


def scrape_hashtag(tag, max_scrolls=15):
    driver.get(f"https://www.instagram.com/explore/tags/{tag}/")
    time.sleep(5)

    print(f"\n🔍 Scraping #{tag}...")
    for i in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    # Try different XPath selectors for posts
    posts = driver.find_elements(By.XPATH, '//a[contains(@href,"/reel/")]')
    
    if not posts:
        print(f"  No reels found with /reel/, trying /p/ selector...")
        try:
            caption = driver.find_element(By.XPATH,
        '//div[contains(@class,"_a9zs")]//span').text
        except:
            caption = ""

    print(f"  Found {len(posts)} posts, extracting URLs...")
    
    # Extract URLs first to avoid stale element reference
    post_urls = []
    for p in posts[:15]:  # Limit to first 15
        try:
            link = p.get_attribute("href")
            if link and ("reel" in link or "/p/" in link):
                post_urls.append(link)
        except:
            pass

    print(f"  Extracted {len(post_urls)} URLs")

    data = []
    for idx, url in enumerate(post_urls):
        try:
            driver.get(url)
            time.sleep(2)

            # Try multiple caption extractors
            caption = ""
            try:
                # Try article > ... > h1 > span (newer Instagram)
                caption = driver.find_element(By.XPATH, '//article//h1//span').text
            except:
                try:
                    # Try the older style
                    caption = driver.find_element(By.XPATH, '//article//h2//span').text
                except:
                    try:
                        # Try article article > ... > span with specific role
                        elements = driver.find_elements(By.XPATH, '//article//div[@role="button"]')
                        for elem in elements:
                            text = elem.text
                            if text and len(text) > 3 and not text in ["See translation", "See more", "Reply"]:
                                caption = text
                                break
                    except:
                        caption = ""

            hashtags = " ".join([w for w in caption.split() if w.startswith("#")])

            data.append({
                "category": tag,
                "caption": caption,
                "hashtags": hashtags,
                "url": url
            })
            
            print(f"  ✓ Post {idx+1}: {caption[:50] if caption else 'No caption'}...")
        except Exception as e:
            print(f"  ✗ Error on {url}: {e}")
            continue

    return data

all_data = []
login_instagram()
for tag in ["finance", "education", "lifestyle", "sports", "technology",'gaming']:
    all_data += scrape_hashtag(tag)

pd.DataFrame(all_data).drop_duplicates().to_csv("group2_instagram_raw.csv", index=False)
driver.quit()
print("Saved group2_instagram_raw.csv")
