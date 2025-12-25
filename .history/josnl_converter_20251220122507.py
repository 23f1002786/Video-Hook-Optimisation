import json 
import pandas as pd 
import os

file_path = "data"

records = []
with open(file_path, 'r', encoding='utf-8') as file:
    for line in file:
        record = json.loads(line)
        records.append(record)
        
df = pd.DataFrame(records)

