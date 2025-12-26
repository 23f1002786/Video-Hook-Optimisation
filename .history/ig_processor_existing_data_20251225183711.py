"""
Instagram Scraper - Using Official Instagram Graph API
This is the recommended way to scrape Instagram data legally
"""

import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

# For using the official Instagram Graph API, you would need:
# 1. Facebook App ID and Access Token
# 2. Instagram Business Account (not personal)
# 3. Use: https://graph.instagram.com/

# Since that requires additional setup, this script enhances existing data
# by combining the old group data into all segments format

def load_existing_data():
    """Load and combine existing Instagram data"""
    data_dir = "data"
    
    all_data = []
    
    # Load group data
    for group in ["group1", "group2"]:
        filepath = os.path.join(data_dir, f"{group}_instagram_raw.csv")
        if os.path.exists(filepath):
            try:
                df = pd.read_csv(filepath)
                if df.empty or len(df) == 0:
                    print(f"⚠ {filepath}: empty file (skipping)")
                    continue
                df['group'] = group
                all_data.append(df)
                print(f"✓ Loaded {filepath}: {len(df)} records")
            except Exception as e:
                print(f"⚠ Error loading {filepath}: {str(e)[:50]} (skipping)")
                continue
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined
    return pd.DataFrame()

def enhance_data_with_segments(df):
    """
    Map existing data to segments S1-S8
    This is a sample mapping - adjust based on your actual requirements
    """
    
    # Sample mapping of categories to segments
    segment_mapping = {
        "entertainment": "S3",  # Boys 13-17
        "music": "S4",           # Girls 13-17
        "dance": "S4",           # Girls 13-17
        "comedy": "S3",          # Boys 13-17
        "education": "S1",       # Boys 8-12
        "tutorial": "S2",        # Girls 8-12
        "food": "S5",            # Men 18-35
        "fashion": "S4",         # Girls 13-17
        "beauty": "S4",          # Girls 13-17
        "fitness": "S5",         # Men 18-35
    }
    
    target_gender_mapping = {
        "S1": "male",
        "S2": "female",
        "S3": "male",
        "S4": "female",
        "S5": "male",
        "S6": "female",
        "S7": "male",
        "S8": "female",
    }
    
    age_group_mapping = {
        "S1": "8-12",
        "S2": "8-12",
        "S3": "13-17",
        "S4": "13-17",
        "S5": "18-35",
        "S6": "18-35",
        "S7": "18-35",
        "S8": "18-35",
    }
    
    country_mapping = {
        "S1": "India",
        "S2": "India",
        "S3": "India",
        "S4": "India",
        "S5": "India",
        "S6": "India",
        "S7": "USA",
        "S8": "USA",
    }
    
    # Map categories to segments
    if 'category' in df.columns:
        df['segment'] = df['category'].map(segment_mapping).fillna('S1')
    else:
        df['segment'] = 'S1'
    
    # Add demographic information
    df['target_gender'] = df['segment'].map(target_gender_mapping)
    df['age_group'] = df['segment'].map(age_group_mapping)
    df['country'] = df['segment'].map(country_mapping)
    df['area_type'] = df['country'].apply(lambda x: 'rural' if x == 'India' else 'urban')
    
    # Add hook analysis columns
    df['hook_text'] = df.get('caption', '')
    df['hook_type'] = 'standard'
    df['delivery_style'] = 'brief'
    df['emotion_type'] = 'neutral'
    df['content_category'] = df.get('category', 'uncategorized')
    df['engagement_label'] = df['content_category'].str.upper()
    df['hashtags'] = df.get('hashtags', '')
    
    # Ensure we have URL column
    if 'url' not in df.columns:
        df['url'] = ''
    
    return df

def format_for_segments(df):
    """Format dataframe to match segment structure"""
    
    required_columns = [
        'segment',
        'hook_text',
        'engagement_label',
        'target_gender',
        'age_group',
        'country',
        'area_type',
        'hook_type',
        'delivery_style',
        'emotion_type',
        'content_category',
        'hashtags',
        'url'
    ]
    
    # Select only required columns
    df_formatted = df[required_columns].copy()
    
    # Handle missing values
    df_formatted = df_formatted.fillna('')
    
    return df_formatted

def main():
    print("\n" + "="*60)
    print("INSTAGRAM DATA PROCESSOR")
    print("="*60)
    
    # Load existing data
    print("\nLoading existing data...")
    df = load_existing_data()
    
    if df.empty:
        print("✗ No existing Instagram data found in data/ directory")
        print("\nTo scrape Instagram data, you have two options:")
        print("\n1. USE OFFICIAL INSTAGRAM GRAPH API (Recommended):")
        print("   - Create a Facebook App: https://developers.facebook.com")
        print("   - Get an Access Token for Instagram Business Account")
        print("   - Use the Graph API for legal, rate-limited access")
        print("\n2. USE MANUAL DATA COLLECTION:")
        print("   - Visit relevant hashtags manually")
        print("   - Download/document posts of interest")
        print("   - Import into the data/ folder as CSV")
        return
    
    print(f"\n✓ Loaded {len(df)} existing records")
    
    # Enhance with segment information
    print("\nEnhancing data with segment mapping...")
    df_enhanced = enhance_data_with_segments(df)
    
    # Format for segments
    print("Formatting data...")
    df_formatted = format_for_segments(df_enhanced)
    
    # Remove duplicates
    df_formatted = df_formatted.drop_duplicates()
    
    # Save
    output_file = "instagram_all_segments.csv"
    df_formatted.to_csv(output_file, index=False)
    
    print(f"\n✓ Saved {output_file} with {len(df_formatted)} records")
    
    # Summary
    print(f"\nData Summary:")
    print(f"  Segments covered: {df_formatted['segment'].unique()}")
    print(f"  Countries: {df_formatted['country'].unique()}")
    print(f"  Categories: {df_formatted['content_category'].nunique()} unique")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main()
