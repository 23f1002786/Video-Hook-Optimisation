import json 
import pandas as pd 
import os

file_path = "data\dataset_instagram-hashtag-scraper-task_2025-11-27_18-35-33-394 (1).jsonl"

records = []
with open(file_path, 'r', encoding='utf-8') as file:
    for line in file:
        record = json.loads(line)
        records.append(record)
        
df = pd.DataFrame(records)

