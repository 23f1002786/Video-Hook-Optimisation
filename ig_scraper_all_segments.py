from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd, re, os
from dotenv import load_dotenv

# Load credentials from environment variables for security
load_dotenv()
INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME", "")
INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD", "")

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
options.add_argument("--disable-notifications")
options.add_argument("--disable-popup-blocking")
options.add_argument("--start-maximized")
options.add_experimental_option("useAutomationExtension", False)
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("prefs", {
    "credentials_enable_service": False,
    "profile.password_manager_enabled": False
})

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
    "S3": {
        "audience": "Boys 13-17 (India)",
        "target_gender": "male",
        "age_group": "13-17",
        "country": "India",
        "area_type": "both",
        "categories": {
            "Mobile Games": ["gaming", "mobilegames", "gameplay", "esports"],
            "Gadgets": ["gadgets", "tech", "unboxing", "review"],
            "Fitness & Sports": ["fitness", "sports", "workout", "training"],
            "Meme / Fun": ["meme", "funny", "humor", "comedy"]
        }
    },
    "S4": {
        "audience": "Girls 13-17 (India)",
        "target_gender": "female",
        "age_group": "13-17",
        "country": "India",
        "area_type": "both",
        "categories": {
            "Beauty & Skincare": ["beauty", "skincare", "makeup", "glow"],
            "Fashion & Style": ["fashion", "style", "outfit", "ootd"],
            "Drawing & Art": ["drawing", "art", "painting", "sketch"],
            "Motivation": ["motivation", "inspiration", "selfcare", "wellness"]
        }
    },
    "S5": {
        "audience": "Men 18-35 (India)",
        "target_gender": "male",
        "age_group": "18-35",
        "country": "India",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "streetfood"],
            "Fitness": ["fitness", "gym", "workout", "transformation"],
            "Finance": ["finance", "investing", "money", "business"],
            "Gadgets": ["gadgets", "tech", "unboxing", "startup"]
        }
    },
    "S6": {
        "audience": "Women 18-35 (India)",
        "target_gender": "female",
        "age_group": "18-35",
        "country": "India",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "indianfood"],
            "Beauty & Skincare": ["beauty", "makeup", "skincare", "glow"],
            "Home Hacks": ["homehacks", "cleaning", "organization", "diy"],
            "Motivation": ["motivation", "inspiration", "selfcare", "wellness"]
        }
    },
    "S7": {
        "audience": "Men 18-35 (USA)",
        "target_gender": "male",
        "age_group": "18-35",
        "country": "USA",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "bbq"],
            "Fitness": ["fitness", "gym", "workout", "transformation"],
            "Finance": ["finance", "investing", "money", "business"],
            "Gadgets": ["gadgets", "tech", "unboxing", "innovation"]
        }
    },
    "S8": {
        "audience": "Women 18-35 (USA)",
        "target_gender": "female",
        "age_group": "18-35",
        "country": "USA",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "baking"],
            "Beauty & Skincare": ["beauty", "makeup", "skincare", "glow"],
            "Home Hacks": ["homehacks", "cleaning", "organization", "diy"],
            "Motivation": ["motivation", "inspiration", "fitness", "wellness"]
        }
    }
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
    """Login to Instagram with enhanced anti-bot handling"""
    if not INSTAGRAM_USERNAME or not INSTAGRAM_PASSWORD:
        print("✗ ERROR: Instagram credentials not found in environment variables")
        print("  Please set INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD in .env file")
        return False
    
    try:
        driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(7)
        
        # Accept cookies popup if present
        try:
            cookie_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Allow') or contains(text(), 'Only allow') or contains(text(), 'Agree')]")
            cookie_button.click()
            time.sleep(2)
        except:
            pass
        
        # Wait for and enter username
        username_field = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        username_field.clear()
        time.sleep(0.5)
        
        # Type slowly to avoid bot detection
        for char in INSTAGRAM_USERNAME:
            username_field.send_keys(char)
            time.sleep(0.05)
        
        time.sleep(1)
        
        # Enter password
        password_field = driver.find_element(By.NAME, "password")
        password_field.clear()
        time.sleep(0.5)
        
        for char in INSTAGRAM_PASSWORD:
            password_field.send_keys(char)
            time.sleep(0.05)
        
        time.sleep(2)
        
        # Find and click login button
        login_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='button']"))
        )
        login_button.click()
        
        # Wait for page transition
        time.sleep(8)
        
        # Check if login was successful by looking for various indicators
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, "//svg[@aria-label='Home'] | //a[contains(@href, '/accounts/edit/')] | //button[contains(@aria-label, 'Create')]"))
            )
            print("✓ Successfully logged in to Instagram")
            time.sleep(3)
            return True
        except:
            # If home indicators not found, check if we're on explore/feed
            current_url = driver.current_url
            if "instagram.com" in current_url and "login" not in current_url:
                print("✓ Successfully logged in to Instagram (redirected)")
                time.sleep(3)
                return True
            raise Exception("Login indicators not found")
        
    except Exception as e:
        print(f"✗ Login failed: {str(e)[:100]}")
        print("\nTroubleshooting steps:")
        print("  1. Check credentials in .env file are correct")
        print("  2. Ensure account doesn't have 2-factor authentication enabled")
        print("  3. Try manually logging in to verify account is accessible")
        print("  4. If account is rate-limited, wait 1-2 hours and try again")
        print("  5. Instagram may be blocking this IP - consider using a VPN")
        
        try:
            driver.save_screenshot("login_error.png")
            print("\n  Screenshot saved: login_error.png")
        except:
            pass
        
        return False


def scrape_hashtag(segment_id, segment_info, category_name, hashtags, max_scrolls=15):
    """Scrape multiple hashtags for a single category with robust error handling"""
    all_results = []
    
    for hashtag in hashtags:
        try:
            driver.get(f"https://www.instagram.com/explore/tags/{hashtag}/")
            time.sleep(4)

            print(f"  🔍 Scraping hashtag #{hashtag}...")
            
            # Scroll to load posts
            last_height = 0
            for scroll_count in range(max_scrolls):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

            # Get all reel/post links - extract before opening to avoid stale elements
            try:
                post_elements = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.XPATH, '//a[contains(@href,"/reel/") or contains(@href,"/p/")]'))
                )
                
                post_urls = []
                for element in post_elements[:20]:  # Limit to first 20 per hashtag
                    try:
                        link = element.get_attribute("href")
                        if link and ("/reel/" in link or "/p/" in link):
                            post_urls.append(link)
                    except StaleElementReferenceException:
                        continue
                
                post_urls = list(set(post_urls))  # Remove duplicates
                print(f"    Found {len(post_urls)} unique posts")
                
                for idx, url in enumerate(post_urls):
                    try:
                        driver.get(url)
                        time.sleep(2)
                        
                        caption = ""
                        try:
                            # Try multiple selectors for caption
                            caption_element = None
                            
                            # Try common caption selectors
                            try:
                                caption_element = driver.find_element(By.XPATH, '//h2[contains(text(), "Caption")]/following-sibling::span')
                            except:
                                pass
                            
                            if not caption_element:
                                try:
                                    caption_element = driver.find_element(By.XPATH, '//div[contains(@class,"caption")]')
                                except:
                                    pass
                            
                            if not caption_element:
                                try:
                                    # More general approach - find text after username
                                    caption_element = driver.find_element(By.XPATH, '//h1/following-sibling::span[1]')
                                except:
                                    pass
                            
                            if caption_element:
                                caption = caption_element.text.strip()
                        
                        except:
                            caption = ""
                        
                        if not caption:
                            print(f"    ⚠ No caption found for {url}")
                            continue
                        
                        hashtags_found = " ".join([w for w in caption.split() if w.startswith("#")])
                        
                        # Analyze hook characteristics
                        hook_analysis = analyze_hook(caption)

                        all_results.append({
                            "segment": segment_id,
                            "hook_text": caption[:500],  # Limit text length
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
                        
                        print(f"      ✓ Post {idx+1} extracted")
                        
                    except Exception as e:
                        print(f"      ✗ Error processing post: {str(e)[:50]}")
                        continue
            
            except Exception as e:
                print(f"    ✗ Error finding posts: {e}")
                continue
                
        except Exception as e:
            print(f"  ✗ Error scraping hashtag #{hashtag}: {e}")
            continue
    
    return all_results


# Main execution
all_data = []

# Test login first
if not login_instagram():
    print("\n✗ Cannot proceed without successful login")
    driver.quit()
    exit(1)

for segment_id in sorted(SEGMENTS.keys()):
    segment_info = SEGMENTS[segment_id]
    print(f"\n{'='*60}")
    print(f"SEGMENT: {segment_id} - {segment_info['audience']}")
    print(f"{'='*60}")
    
    for category_name, hashtags in segment_info["categories"].items():
        print(f" Category: {category_name}")
        category_data = scrape_hashtag(segment_id, segment_info, category_name, hashtags, max_scrolls=10)
        all_data.extend(category_data)
        print(f"  Total extracted: {len(category_data)}")
        time.sleep(2)  # Delay between categories

# Save consolidated CSV
df = pd.DataFrame(all_data).drop_duplicates()
df.to_csv("instagram_all_segments.csv", index=False)
driver.quit()
print(f"\n✓ Saved instagram_all_segments.csv with {len(df)} records")

if len(df) == 0:
    print("\n⚠ WARNING: No data was scraped. Check:")
    print("  1. Instagram login was successful")
    print("  2. Hashtags exist and have posts")
    print("  3. Network connection is stable")
