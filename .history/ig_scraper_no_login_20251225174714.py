from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd, re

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


def scrape_hashtag_no_login(segment_id, segment_info, category_name, hashtags, max_scrolls=10):
    """Scrape Instagram hashtag pages WITHOUT login (uses public data only)"""
    all_results = []
    
    for hashtag in hashtags:
        try:
            url = f"https://www.instagram.com/explore/tags/{hashtag}/"
            print(f"  🔍 Scraping hashtag #{hashtag}...")
            driver.get(url)
            time.sleep(4)
            
            # Handle potential popups
            try:
                close_popup = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Close')]")
                close_popup.click()
                time.sleep(1)
            except:
                pass
            
            # Scroll to load posts
            scroll_pause = 0
            for scroll_count in range(max_scrolls):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Extract post links from hashtag page (no login needed)
            post_links = []
            try:
                # Find all post containers
                articles = driver.find_elements(By.XPATH, "//article//a[contains(@href, '/p/')]")
                
                for article in articles[:15]:  # Limit to 15 per hashtag
                    try:
                        link = article.get_attribute("href")
                        if link and "/p/" in link:
                            post_links.append(link)
                    except StaleElementReferenceException:
                        continue
                
                post_links = list(set(post_links))  # Remove duplicates
                print(f"    Found {len(post_links)} posts")
                
            except Exception as e:
                print(f"    ⚠ Error finding posts: {str(e)[:50]}")
                continue
            
            # Extract captions from each post
            for idx, post_url in enumerate(post_links):
                try:
                    driver.get(post_url)
                    time.sleep(2)
                    
                    caption = ""
                    try:
                        # Wait for caption to load
                        caption_elem = WebDriverWait(driver, 8).until(
                            EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Caption')]/following-sibling::span | //div[contains(@class, 'caption')]//span"))
                        )
                        caption = caption_elem.text.strip()
                    except TimeoutException:
                        # Try alternative selectors
                        try:
                            caption_elem = driver.find_element(By.XPATH, "//div[contains(@class, '_a9zs')]//span")
                            caption = caption_elem.text.strip()
                        except:
                            caption = ""
                    
                    if not caption:
                        print(f"    ⚠ No caption for post {idx+1}")
                        continue
                    
                    hashtags_found = " ".join([w for w in caption.split() if w.startswith("#")])
                    hook_analysis = analyze_hook(caption)
                    
                    all_results.append({
                        "segment": segment_id,
                        "hook_text": caption[:500],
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
                        "url": post_url
                    })
                    
                    print(f"      ✓ Post {idx+1} extracted")
                    
                except Exception as e:
                    print(f"      ✗ Error processing post: {str(e)[:50]}")
                    continue
        
        except Exception as e:
            print(f"  ✗ Error scraping #{hashtag}: {str(e)[:50]}")
            continue
    
    return all_results


# Main execution
print("\n" + "="*60)
print("INSTAGRAM SCRAPER - NO LOGIN REQUIRED")
print("(Using public hashtag pages)")
print("="*60)

all_data = []

for segment_id in sorted(SEGMENTS.keys()):
    segment_info = SEGMENTS[segment_id]
    print(f"\n{'='*60}")
    print(f"SEGMENT: {segment_id} - {segment_info['audience']}")
    print(f"{'='*60}")
    
    for category_name, hashtags in segment_info["categories"].items():
        print(f" Category: {category_name}")
        category_data = scrape_hashtag_no_login(segment_id, segment_info, category_name, hashtags, max_scrolls=8)
        all_data.extend(category_data)
        print(f"  Extracted: {len(category_data)} posts")
        time.sleep(3)  # Delay between categories to avoid rate limiting

# Save consolidated CSV
df = pd.DataFrame(all_data).drop_duplicates()
df.to_csv("instagram_all_segments.csv", index=False)
driver.quit()

print(f"\n{'='*60}")
print(f"✓ Scraping complete!")
print(f"✓ Saved instagram_all_segments.csv with {len(df)} records")
print(f"{'='*60}\n")

if len(df) == 0:
    print("⚠ WARNING: No data was scraped. Possible reasons:")
    print("  1. Network connection issue")
    print("  2. Instagram is blocking the scraper IP")
    print("  3. Hashtags don't exist or have no posts")
    print("  Consider using a VPN or trying with different hashtags")
