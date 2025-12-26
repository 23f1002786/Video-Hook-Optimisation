from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd, re

# Instagram credentials
INSTAGRAM_USERNAME = "intern.devishi@gmail.com"
INSTAGRAM_PASSWORD = "data@base123"

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def analyze_hook(text):
    """Analyze hook characteristics"""
    text_lower = text.lower() if text else ""
    
    # Emotion type detection
    emotions = {
        "joy": ["happy", "laugh", "fun", "amazing", "love", "awesome", "incredible"],
        "surprise": ["shocking", "unexpected", "insane", "crazy", "unbelievable"],
        "curiosity": ["wait", "you won't", "let me", "check this", "see how"],
        "fear": ["danger", "beware", "warning", "avoid", "don't"],
        "anger": ["hate", "furious", "mad", "angry", "annoyed"]
    }
    
    emotion_type = "neutral"
    for emotion, keywords in emotions.items():
        if any(keyword in text_lower for keyword in keywords):
            emotion_type = emotion
            break
    
    # Hook type detection
    hook_type = "standard"
    if any(word in text_lower for word in ["question", "what", "why", "how"]):
        hook_type = "question"
    elif any(word in text_lower for word in ["wait", "but", "however"]):
        hook_type = "curiosity_gap"
    elif any(word in text_lower for word in ["don't", "never", "avoid", "stop"]):
        hook_type = "negative"
    
    # Delivery style
    delivery_style = "standard"
    if len(text or "") > 100:
        delivery_style = "detailed"
    elif len(text or "") < 20:
        delivery_style = "brief"
    
    return {
        "emotion_type": emotion_type,
        "hook_type": hook_type,
        "delivery_style": delivery_style
    }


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
            
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            try:
                caption = driver.find_element(By.XPATH,
                    '//div[contains(@class,"_a9zs")]//span').text
            except:
                caption = ""
                break
                    except:
                        caption = ""

            hashtags = " ".join([w for w in caption.split() if w.startswith("#")])
            
            # Analyze hook characteristics
            hook_analysis = analyze_hook(caption)

            data.append({
                "hook_text": caption,
                "engagement_label": tag.upper(),
                "target_gender": "all",
                "age_group": "13-55",
                "country": "global",
                "area_type": "both",
                "hook_type": hook_analysis["hook_type"],
                "delivery_style": hook_analysis["delivery_style"],
                "emotion_type": hook_analysis["emotion_type"],
                "content_category": tag,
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
for tag in ["entertainment","travel","food"]:
    all_data += scrape_hashtag(tag)

pd.DataFrame(all_data).drop_duplicates().to_csv("group1_instagram_raw.csv", index=False)
driver.quit()
print("Saved group1_instagram_raw.csv")
