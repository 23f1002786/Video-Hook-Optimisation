import json 
import pandas as pd 
import os

data_dir = "data"

records = []

for filename in os.listdir(data_dir):
    if filename.endswith(".jsonl"):
        file_path = os.path.join(data_dir, filename)
        
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                records.append(json.loads(line))

        
df = pd.DataFrame(records)

os.makedirs("csv", exist_ok=True)
output_path = "csv/instagram_merged.csv"
df.to_csv(output_path, index=False)

df.to_csv(output_path, index=False)

print("Saved:", output_path)
print("Shape:", df.shape)
