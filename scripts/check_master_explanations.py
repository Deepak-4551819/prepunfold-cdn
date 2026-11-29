import json
import re

with open('scripts/extracted_tgt_pgt_history_master.json', 'r', encoding='utf-8') as f:
    master = json.load(f)

print(f"Master records: {len(master)}")

# Check a few questions:
keywords = ["इण्डिका", "मेगस्थनीज", "बिन्दुसार", "मौर्य वंश के ठीक बाद", "पाटलिपुत्र का प्रशासन"]
found = {}
for q in master:
    q_hi = q.get('questionTextHi', '')
    for kw in keywords:
        if kw in q_hi and kw not in found:
            found[kw] = q

for kw, q in found.items():
    print('='*50)
    print(f"KW: {kw}")
    print(f"Q: {q.get('questionTextHi')[:60]}")
    print(f"Exp: {q.get('explanationHi')[:120] if q.get('explanationHi') else None}")
    print(f"Tag: {q.get('examTag')}")
