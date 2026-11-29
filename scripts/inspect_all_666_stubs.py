import json
import re

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

# Group by unique questionTextHi
unique_qs = {}
for s in stubs:
    q_hi = s.get('questionTextHi', '').strip()
    if q_hi not in unique_qs:
        unique_qs[q_hi] = s

print(f"Total unique questions to explain: {len(unique_qs)}")

# Check how many have some text beyond exam tags
with_content = 0
pure_tag = 0
for q_hi, s in unique_qs.items():
    exp_hi = s.get('explanationHi', '')
    exp_en = s.get('explanationEn', '')
    # Strip known wrapper
    c_hi = re.sub(r'\[Solution:.*?\]', '', exp_hi)
    c_hi = re.sub(r'Correct option is.*?\.', '', c_hi)
    c_hi = re.sub(r'\(सही उत्तर विकल्प.*?\)', '', c_hi).strip()

    c_en = re.sub(r'\[Solution:.*?\]', '', exp_en)
    c_en = re.sub(r'Correct option is.*?\.', '', c_en)
    c_en = re.sub(r'\(The correct answer is.*?\)', '', c_en).strip()

    if len(c_hi) > 40 and not all(t in 'UP PGT TGT GIC Lect Exam UPPCS UGC NET' for t in c_hi.split()):
        with_content += 1
    else:
        pure_tag += 1

print(f"With content to clean/expand: {with_content}")
print(f"Pure tag stubs: {pure_tag}")
