from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv
import re

# Instagram credentials
INSTAGRAM_USERNAME = "intern.devishi@gmail.com"
INSTAGRAM_PASSWORD = "data@base123"

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# Define all segments with their metadata
SEGMENTS = {
    "S1": {
        "audience": "Boys 8-12 (India)",
        "target_gender": "male",
        "age_group": "8-12",
        "country": "India",
        "area_type": "rural",
        "categories": {
            "Cartoon & Toys": ["cartoon", "toys", "animation", "figures"],
            "Kids Food": ["kidsfood", "snacks", "recipes", "cooking"],
            "Simple Science": ["science", "experiments", "stem", "learning"],
            "Games & Challenges": ["games", "challenges", "gaming", "fun"]
        }
    },
    "S2": {
        "audience": "Girls 8-12 (India)",
        "target_gender": "female",
        "age_group": "8-12",
        "country": "India",
        "area_type": "rural",
        "categories": {
            "Crafts & DIY": ["crafts", "diy", "making", "creative"],
            "Kids Food": ["kidsfood", "snacks", "recipes", "cooking"],
            "Drawing & Art": ["drawing", "art", "painting", "sketch"],
            "Cute Pets": ["pets", "animals", "cute", "adorable"]
        }
    },
}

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
        
        # Click login button
        login_button = driver.find_element(By.XPATH, "//button[contains(., 'Log in')]")
        login_button.click()
        time.sleep(5)
        
        print("✓ Successfully logged in to Instagram")
    except Exception as e:
        print(f"✗ Login failed: {e}")

def scrape_hashtag(segment_id, segment_info, category_name, hashtags, max_scrolls=15):
    """Scrape multiple hashtags for a single category"""
    all_results = []
    
    for hashtag in hashtags:
        driver.get(f"https://www.instagram.com/explore/tags/{hashtag}/")
        time.sleep(4)

        print(f"  🔍 Scraping hashtag #{hashtag}...")
        
        for i in range(max_scrolls):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        # Try different XPath selectors for posts
        posts = driver.find_elements(By.XPATH, '//a[contains(@href,"/reel/")]')
        
        if not posts:
            posts = driver.find_elements(By.XPATH, '//a[contains(@href,"/p/")]')
        
        print(f"    Found {len(posts)} posts")
        
        # Extract URLs first to avoid stale element reference
        post_urls = []
        for p in posts[:15]:  # Limit to first 15 per hashtag
            try:
                link = p.get_attribute("href")
                if link and ("reel" in link or "/p/" in link):
                    post_urls.append(link)
            except:
                pass

        print(f"    Extracted {len(post_urls)} URLs")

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

                hashtags_found = " ".join([w for w in caption.split() if w.startswith("#")])
                
                # Analyze hook characteristics
                hook_analysis = analyze_hook(caption)

                all_results.append({
                    "segment": segment_id,
                    "hook_text": caption,
                    "engagement_label": category_name.upper(),
                    "target_gender": segment_info["target_gender"],
                    "age_group": segment_info["age_group"],
                    "country": segment_info["country"],
                    "area_type": segment_info["area_type"],
                    "hook_type": hook_analysis["hook_type"],
                    "delivery_style": hook_analysis["delivery_style"],
                    "emotion_type": hook_analysis["emotion_type"],
                    "content_category": category_name,
                    "hashtags": hashtags_found,
                    "url": url
                })
            except Exception as e:
                continue
    
    return all_results

# Main execution
login_instagram()

# Write CSV directly to avoid pandas memory issues
csv_file = "instagram_all_segments.csv"
fieldnames = ["segment", "hook_text", "engagement_label", "target_gender", "age_group", "country", 
              "area_type", "hook_type", "delivery_style", "emotion_type", "content_category", "hashtags", "url"]

with open(csv_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    
    for segment_id in sorted(SEGMENTS.keys()):
        segment_info = SEGMENTS[segment_id]
        print(f"\n{'='*60}")
        print(f"SEGMENT: {segment_id} - {segment_info['audience']}")
        print(f"{'='*60}")
        
        for category_name, hashtags in segment_info["categories"].items():
            category_data = scrape_hashtag(segment_id, segment_info, category_name, hashtags, max_scrolls=10)
            for row in category_data:
                writer.writerow(row)
            time.sleep(2)  # Delay between categories

driver.quit()
print(f"\n✓ Saved instagram_all_segments.csv")
