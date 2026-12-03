import json
import pandas as pd
import os

# 1. Zielordner auf deinem Mac definieren und automatisch erstellen
output_dir = '/Users/timoschmidt/Desktop/UNI ULM WIN/HiWi/SNA Projekt Scraping/data/RUN1_Filter_'
os.makedirs(output_dir, exist_ok=True)

# 2. Exakter, absoluter Pfad zur ID-Datei im Ordner 'RUN 1'
id_file = '/Users/timoschmidt/Desktop/UNI ULM WIN/HiWi/SNA Projekt Scraping/data/RUN 1/12_13_sep_data_RUN1.json'

# 3. Retweeter-JSON Pfade
retweets_paths = [
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-11_13-32-08-951.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-11_14-15-18-091.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-11_14-42-57-716.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-11_14-53-00-814.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-12_08-09-48-761.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-12_13-46-00-166.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-12_14-59-21-023.json',
    'Retweets_Quote RUN1/dataset_x-twitter-retweeters-scraper_2026-11-12_15-11-31-889.json'
]

# 4. Erlaubte Tweet-IDs einlesen
if not os.path.exists(id_file):
    raise FileNotFoundError(f"Die ID-Datei wurde unter folgendem Pfad nicht gefunden: {id_file}")

with open(id_file, 'r', encoding='utf-8') as f:
    allowed_tweets_data = json.load(f)

allowed_tweet_ids = set()
for item in allowed_tweets_data:
    if isinstance(item, dict):
        tid = item.get('id') or item.get('tweet_id')
        if tid:
            allowed_tweet_ids.add(str(tid))
    else:
        allowed_tweet_ids.add(str(item))

print(f"-> Erlaubte Tweet-IDs geladen: {len(allowed_tweet_ids)}")

# 5. Alle Retweeter-JSONs einlesen
all_items = []
for file_path in retweets_paths:
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = json.load(f)
            if isinstance(content, list):
                all_items.extend(content)
    else:
        print(f"Hinweis: Datei nicht gefunden (übersprungen): {file_path}")

print(f"-> Gesamte Roh-Einträge geladen: {len(all_items)}")

# 6. Filtern und Kanten bauen
records = []
for item in all_items:
    tid = str(item.get("tweet_id"))
    if tid in allowed_tweet_ids:
        source = item.get("screen_name") or item.get("user_id")
        if source:
            records.append({
                "source": str(source),
                "target": tid
            })

df = pd.DataFrame(records)
df_cleaned = df.drop_duplicates(subset=['source'])
print(f"-> Eindeutige Kanten nach Filterung & Deduplizierung: {len(df_cleaned)}")

# 7. Abspeichern im Zielordner
output_file = os.path.join(output_dir, "RUN1_12_13_sep_edges.csv")
df_cleaned.to_csv(output_file, index=False)

print(f"ERFOLGREICH GESPEICHERT UNTER:\n -> {output_file}")
