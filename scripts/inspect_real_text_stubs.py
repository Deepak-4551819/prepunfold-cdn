import json
import re

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

has_real = []
for it in items:
    eh = it.get('explanationHi', '')
    ee = it.get('explanationEn', '')
    # remove wrappers
    c_h = re.sub(r'\[Solution:.*?\]', '', eh)
    c_h = re.sub(r'Correct option is.*?\.', '', c_h)
    c_h = re.sub(r'\(सही उत्तर विकल्प.*?\)', '', c_h).strip()

    c_e = re.sub(r'\[Solution:.*?\]', '', ee)
    c_e = re.sub(r'Correct option is.*?\.', '', c_e)
    c_e = re.sub(r'\(The correct answer is.*?\)', '', c_e).strip()

    if len(c_h) > 50 and not all(w in 'UP PGT TGT GIC Lect Exam UGC NET Paper' for w in c_h.split()):
        has_real.append((it['qids'][0], c_e, c_h))

print(f"Items with real explanation text: {len(has_real)}")
for qid, ce, ch in has_real[:10]:
    print('='*50)
    print(qid)
    print("EN:", ce[:80])
    print("HI:", ch[:80])
