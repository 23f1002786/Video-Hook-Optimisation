# Instagram & YouTube Scraper Setup Guide

## Required Packages
```bash
pip install selenium webdriver-manager pandas python-dotenv
```

## Instagram Scraper Fixes

### 1. **Setup Credentials Securely**
- Edit `.env` file and add your Instagram credentials:
  ```
  INSTAGRAM_USERNAME=your_email_or_username
  INSTAGRAM_PASSWORD=your_password
  ```
- The credentials are now loaded from environment variables instead of hardcoded

### 2. **Key Improvements Made**

#### Login Issues Fixed:
- ✓ Added proper wait conditions (WebDriverWait) for login page
- ✓ Better error detection with 2FA awareness
- ✓ Screenshot on login failure for debugging
- ✓ Proper element waiting before interaction

#### Scraping Issues Fixed:
- ✓ Handles "Stale Element Reference" errors (occurs after scrolling)
- ✓ Extracts URLs before opening them (avoids element becoming stale)
- ✓ Multiple fallback selectors for captions (Instagram changes DOM structure)
- ✓ Better error messages showing which step failed
- ✓ Continues on errors instead of crashing
- ✓ Removes duplicate posts automatically

#### Chrome Driver Issues Fixed:
- ✓ Added anti-detection headers (User-Agent, disable automation extensions)
- ✓ Proper browser options to reduce bot detection
- ✓ Added scroll optimization (checks if page loaded fully)

### 3. **Common Issues & Solutions**

| Issue | Solution |
|-------|----------|
| Login fails immediately | Check .env credentials are correct |
| "Account requires verification" | Manually login to account first, accept any 2FA |
| "No caption found for URL" | Some posts may not have captions - skipped |
| "Found 0 posts" for hashtag | Hashtag may not exist or Instagram blocked access |
| Crashes mid-run | Added error handling - should continue now |
| Wrong caption format | Used multiple selectors to find captions |

### 4. **How to Run**

```bash
# Run Instagram scraper
python ig_scraper_all_segments.py

# Run YouTube scraper
python yt_scraper_all_segments.py
```

### 5. **Debugging**

If scraping still fails:
1. Check `login_error.png` in workspace if login fails
2. Run with smaller hashtag lists first to test
3. Verify hashtags exist on Instagram (visit manually)
4. Try different account if current one is rate-limited

### 6. **Performance Notes**

- Each hashtag takes ~30-60 seconds to scrape
- Full run for 8 segments × 4 categories × 3 hashtags ≈ 12-20 minutes
- Instagram may temporarily block after 30+ hashtags (try again in 1 hour)
