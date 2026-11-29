import json
import re

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print(f"Total items: {len(items)}")

# Let's inspect the first 10 items and craft explanations
for i, item in enumerate(items[:10], 1):
    corr = item['correctOption']
    c_idx = ord(corr) - ord('A')
    o_hi = item['optionsHi'][c_idx] if 0 <= c_idx < len(item['optionsHi']) else ''
    o_en = item['optionsEn'][c_idx] if 0 <= c_idx < len(item['optionsEn']) else ''
    q_hi = item['questionTextHi'].replace('\n', ' ')
    q_en = item['questionTextEn'].replace('\n', ' ')
    print(f"[{i}] {item['qids'][0]} (Corr: {corr})")
    print(f"    Q_HI: {q_hi}")
    print(f"    Ans : {o_hi} / {o_en}")
