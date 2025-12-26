from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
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
        posts = driver.find_elements(By.XPATH, '//a[contains(@href,"/p/")]')
    
    if not posts:
        print(f"  No posts found, trying img selector...")
        posts = driver.find_elements(By.XPATH, '//article//img[@alt]')
    
    print(f"  Found {len(posts)} posts")

    data = []
    for idx, p in enumerate(posts[:10]):  # Limit to first 10 to avoid timeout
        try:
            link = p.get_attribute("href")
            if not link:
                continue
                
            driver.get(link)
            time.sleep(2)

            try:
                caption = driver.find_element(By.XPATH,'//h2/span | //div[@role="button"]/span').text
            except:
                caption = ""

            hashtags = " ".join([w for w in caption.split() if w.startswith("#")])

            data.append({
                "category": tag,
                "caption": caption,
                "hashtags": hashtags,
                "url": link
            })
            
            print(f"  ✓ Post {idx+1}: {caption[:50] if caption else 'No caption'}...")

            driver.back()
            time.sleep(1)
        except Exception as e:
            print(f"  ✗ Error processing post: {e}")
            continue

    return data

all_data = []
login_instagram()
for tag in ["entertainment","travel","food"]:
    all_data += scrape_hashtag(tag)

pd.DataFrame(all_data).drop_duplicates().to_csv("group1_instagram_raw.csv", index=False)
driver.quit()
print("Saved group1_instagram_raw.csv")
