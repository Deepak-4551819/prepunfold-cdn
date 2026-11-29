import json
import re

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

has_real_hi = 0
has_real_en = 0
pure_stubs = 0
vikalp_both = 0

for s in stubs:
    exp_hi = s.get('explanationHi', '')
    exp_en = s.get('explanationEn', '')

    # Strip wrappers
    clean_hi = re.sub(r'\[Solution:.*?\]', '', exp_hi)
    clean_hi = re.sub(r'Correct option is.*?\.', '', clean_hi)
    clean_hi = re.sub(r'\(सही उत्तर विकल्प.*?\)', '', clean_hi).strip()

    clean_en = re.sub(r'\[Solution:.*?\]', '', exp_en)
    clean_en = re.sub(r'Correct option is.*?\.', '', clean_en)
    clean_en = re.sub(r'\(The correct answer is.*?\)', '', clean_en).strip()

    is_real_hi = len(clean_hi) > 50 and not any(tag in clean_hi for tag in ['Exam', 'Lect', 'PGT', 'TGT', 'GIC', 'UGC', 'NET', 'SET', 'RPSC', 'UPPCS', 'Paper'])
    is_real_en = len(clean_en) > 50 and not any(tag in clean_en for tag in ['Exam', 'Lect', 'PGT', 'TGT', 'GIC', 'UGC', 'NET', 'SET', 'RPSC', 'UPPCS', 'Paper'])

    if is_real_hi and is_real_en:
        # Both already have text, just had wrapper / vikalp attached
        vikalp_both += 1
    elif is_real_hi:
        has_real_hi += 1
    elif is_real_en:
        has_real_en += 1
    else:
        pure_stubs += 1

print(f"Total stubs to fix: {len(stubs)}")
print(f"Both had real text (just remove wrapper/vikalp): {vikalp_both}")
print(f"Real text in Hindi (need English): {has_real_hi}")
print(f"Real text in English (need Hindi): {has_real_en}")
print(f"Pure stubs in both (need real historical explanation): {pure_stubs}")
