import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

# 1. Exact Roman Numerals: 'List - घघ', 'dhgh', 'ghgh', 'GhaV'
roman_qs = []
for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        q_en = q.get('questionTextEn') or ''
        q_hi = q.get('questionTextHi') or ''
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []
        all_text = ' '.join([q_en, q_hi] + opts_en + opts_hi)

        patterns = [
            r'List\s*[-–—]\s*घघ',
            r'\bdhgh\b',
            r'\bghgh\b',
            r'\bGhaV\b',
            r'\bGhgh\b',
            r'\bghghgh\b',
            r'\bDhV\b',
            r'List\s*[-–—]\s*ghgh',
            r'\(घघ्घ\)',
            r'\(घघ\)',
            r'\(घV\)',
            r'\(घव\)'
        ]
        found = []
        for p in patterns:
            if re.search(p, all_text):
                found.append(p)
        if found:
            roman_qs.append((qid, found, fp))

print(f'Total Roman Corrupt Qs: {len(roman_qs)}')
for qid, fnd, fp in roman_qs[:30]:
    print(f'  {qid}: {fnd}')

# 2. Duplicate / Truncated Options (13 Qs)
bad_opt_qs = []
for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        # Check for duplicates (case insensitive, trimmed)
        oe_clean = [o.strip().lower() for o in opts_en]
        oh_clean = [o.strip() for o in opts_hi]

        is_dup_en = len(set(oe_clean)) < 4
        is_dup_hi = len(set(oh_clean)) < 4

        # Truncated like 'Only', '1 and', '3 and', 'of A', etc.
        is_trunc_en = any(re.match(r'^(?:only|1 and|2 and|3 and|4 and|of [a-d])$', o, re.I) for o in oe_clean)
        is_trunc_hi = any(re.match(r'^(?:केवल|1 और|2 और|3 और|4 और)$', o) for o in oh_clean)

        # Combo options like '1 and', '2 and'
        if is_dup_en or is_dup_hi or is_trunc_en or is_trunc_hi:
            bad_opt_qs.append((qid, is_dup_en, is_dup_hi, is_trunc_en, is_trunc_hi, opts_en, opts_hi))

print(f'Total Bad Options Qs: {len(bad_opt_qs)}')
for qid, de, dh, te, th, oe, oh in bad_opt_qs:
    print(f'  {qid} | dup_en={de}, dup_hi={dh}, trunc_en={te}, trunc_hi={th} | EN: {oe} | HI: {oh}')
