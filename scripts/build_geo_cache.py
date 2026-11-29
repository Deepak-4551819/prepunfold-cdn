import json
import glob
import os
import re

cache = {}

# 1. Load history translation cache if available
hist_cache_file = "scripts/history_translation_cache.json"
if os.path.exists(hist_cache_file):
    try:
        with open(hist_cache_file, "r", encoding="utf-8") as f:
            h_data = json.load(f)
            for k, v in h_data.items():
                if k.strip() and v.strip():
                    cache[k.strip()] = v.strip()
                    cache[v.strip()] = k.strip()
        print(f"Loaded {len(cache)} entries from history translation cache.")
    except Exception as e:
        print(f"Error loading history cache: {e}")

# 2. Load existing 1,444 questions from topic_tests
existing_files = sorted(glob.glob("tests/teaching/tgt_pgt_geography/topic_tests/*.json"))
loaded_existing = 0
for ef in existing_files:
    try:
        with open(ef, "r", encoding="utf-8") as f:
            d = json.load(f)
        for q in d.get("questions", []):
            q_hi = q.get("questionTextHi", "").strip()
            q_en = q.get("questionTextEn", "").strip()
            if q_hi and q_en:
                cache[q_hi] = q_en
                loaded_existing += 1

            opts_hi = q.get("optionsHi", [])
            opts_en = q.get("optionsEn", [])
            for o_hi, o_en in zip(opts_hi, opts_en):
                if o_hi.strip() and o_en.strip():
                    cache[o_hi.strip()] = o_en.strip()
    except Exception as e:
        print(f"Error reading {ef}: {e}")

print(f"Loaded {loaded_existing} questions from existing topic tests into cache.")
print(f"Total entries in geography translation cache: {len(cache)}")

with open("scripts/geo_translation_cache.json", "w", encoding="utf-8") as f:
    json.dump(cache, f, ensure_ascii=False, indent=2)
print("Saved scripts/geo_translation_cache.json.")
