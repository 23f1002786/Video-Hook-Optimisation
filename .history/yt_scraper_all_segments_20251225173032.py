from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd, re

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

# Define all segments with their metadata and keywords
SEGMENTS = {
    "S1": {
        "audience": "Boys 8-12 (India)",
        "target_gender": "male",
        "age_group": "8-12",
        "country": "India",
        "area_type": "rural",
        "categories": {
            "Cartoon & Toys": ["cartoon", "toys", "animation", "figures"],
            "Kids Food": ["kids food", "snacks", "recipes", "cooking"],
            "Simple Science": ["science", "experiments", "STEM", "learning"],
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
            "Crafts & DIY": ["crafts", "DIY", "making", "creative"],
            "Kids Food": ["kids food", "snacks", "recipes", "cooking"],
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
            "Mobile Games": ["gaming", "mobile games", "gameplay", "esports"],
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
            "Beauty & Skincare": ["beauty", "skincare", "makeup", "cosmetics"],
            "Fashion & Style": ["fashion", "style", "outfit", "clothing"],
            "Drawing & Art": ["drawing", "art", "painting", "sketch"],
            "Motivation": ["motivation", "inspiration", "quotes", "positivity"]
        }
    },
    "S5": {
        "audience": "Men 18-35 (India)",
        "target_gender": "male",
        "age_group": "18-35",
        "country": "India",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "cuisine"],
            "Fitness": ["fitness", "workout", "gym", "bodybuilding"],
            "Finance": ["finance", "money", "investment", "business"],
            "Gadgets": ["gadgets", "tech", "phones", "electronics"]
        }
    },
    "S6": {
        "audience": "Women 18-35 (India)",
        "target_gender": "female",
        "age_group": "18-35",
        "country": "India",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "cuisine"],
            "Beauty & Skincare": ["beauty", "skincare", "makeup", "wellness"],
            "Home Hacks": ["home hacks", "cleaning", "organizing", "DIY"],
            "Motivation": ["motivation", "inspiration", "self-care", "wellness"]
        }
    },
    "S7": {
        "audience": "Men 18-35 (USA)",
        "target_gender": "male",
        "age_group": "18-35",
        "country": "USA",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "cuisine"],
            "Fitness": ["fitness", "workout", "gym", "bodybuilding"],
            "Finance": ["finance", "money", "investment", "business"],
            "Gadgets": ["gadgets", "tech", "phones", "electronics"]
        }
    },
    "S8": {
        "audience": "Women 18-35 (USA)",
        "target_gender": "female",
        "age_group": "18-35",
        "country": "USA",
        "area_type": "urban",
        "categories": {
            "Food & Recipes": ["food", "recipes", "cooking", "cuisine"],
            "Beauty & Skincare": ["beauty", "skincare", "makeup", "wellness"],
            "Home Hacks": ["home hacks", "cleaning", "organizing", "DIY"],
            "Motivation": ["motivation", "inspiration", "self-care", "wellness"]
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


def scrape_category(segment_id, segment_info, category_name, keywords, max_scrolls=20):
    """Scrape multiple keywords for a single category"""
    all_results = []
    
    for keyword in keywords:
        url = f"https://www.youtube.com/results?search_query={keyword}+shorts"
        driver.get(url)
        time.sleep(5)

        print(f"  🔍 Scraping keyword: '{keyword}'...")
        
        for i in range(max_scrolls):
            driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
            time.sleep(2)

        # Try multiple selectors to find video titles
        cards = driver.find_elements(By.XPATH, '//a[@id="video-title"]')
        
        if not cards:
            cards = driver.find_elements(By.XPATH, '//ytd-video-renderer//a[@id="video-title-link"]')
        
        if not cards:
            cards = driver.find_elements(By.XPATH, '//a[contains(@href, "/shorts/")]')

        print(f"    Found {len(cards)} videos")

        for idx, c in enumerate(cards):
            try:
                title = c.get_attribute("title")
                if not title:
                    title = c.text
                
                link = c.get_attribute("href")
                
                # Ensure we have a full URL
                if link and not link.startswith("http"):
                    link = "https://youtube.com" + link
                
                if link and ("/shorts/" in link or "youtube.com/watch" in link):
                    hook_analysis = analyze_hook(title)
                    all_results.append({
                        "segment": segment_id,
                        "hook_text": title,
                        "engagement_label": category_name.upper(),
                        "target_gender": segment_info["target_gender"],
                        "age_group": segment_info["age_group"],
                        "country": segment_info["country"],
                        "area_type": segment_info["area_type"],
                        "hook_type": hook_analysis["hook_type"],
                        "delivery_style": hook_analysis["delivery_style"],
                        "emotion_type": hook_analysis["emotion_type"],
                        "content_category": category_name,
                        "url": link
                    })
            except Exception as e:
                continue
    
    return all_results


# Main execution
all_data = []

for segment_id in sorted(SEGMENTS.keys()):
    segment_info = SEGMENTS[segment_id]
    print(f"\n{'='*60}")
    print(f"SEGMENT: {segment_id} - {segment_info['audience']}")
    print(f"{'='*60}")
    
    for category_name, keywords in segment_info["categories"].items():
        category_data = scrape_category(segment_id, segment_info, category_name, keywords, max_scrolls=15)
        all_data.extend(category_data)
        time.sleep(2)  # Delay between categories

# Save consolidated CSV
df = pd.DataFrame(all_data).drop_duplicates()
df.to_csv("youtube_all_segments.csv", index=False)
driver.quit()
print(f"\n✓ Saved youtube_all_segments.csv with {len(df)} records")
