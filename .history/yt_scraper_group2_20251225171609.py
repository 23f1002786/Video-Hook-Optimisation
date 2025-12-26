from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time, pandas as pd, re

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))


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


def scrape_category(query, max_scrolls=20):
    url = f"https://www.youtube.com/results?search_query={query}+shorts"
    driver.get(url)
    time.sleep(5)

    print(f"\n🔍 Scraping YouTube Shorts for '{query}'...")
    
    for i in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
        time.sleep(2)

    # Try multiple selectors to find video titles
    cards = driver.find_elements(By.XPATH, '//a[@id="video-title"]')
    
    if not cards:
        print(f"  No videos found with standard selector, trying alternative...")
        cards = driver.find_elements(By.XPATH, '//ytd-video-renderer//a[@id="video-title-link"]')
    
    if not cards:
        print(f"  Trying another selector...")
        cards = driver.find_elements(By.XPATH, '//a[contains(@href, "/shorts/")]')

    print(f"  Found {len(cards)} videos")

    data = []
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
                data.append({
                    "hook_text": title,
                    "engagement_label": query.upper(),
                    "target_gender": "all",
                    "age_group": "13-55",
                    "country": "global",
                    "area_type": "both",
                    "hook_type": hook_analysis["hook_type"],
                    "delivery_style": hook_analysis["delivery_style"],
                    "emotion_type": hook_analysis["emotion_type"],
                    "content_category": query,
                    "url": link
                })
                print(f"  ✓ {idx+1}: {title[:60]}...")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            continue
    
    return data

all_data = []
for cat in ["finance", "education", "lifestyle", "sports", "technology",'gaming']:
    all_data += scrape_category(cat)

pd.DataFrame(all_data).drop_duplicates().to_csv("group2_youtube_raw.csv", index=False)
driver.quit()
print("Saved group2_youtube_raw.csv")
