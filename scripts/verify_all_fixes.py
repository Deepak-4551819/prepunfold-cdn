import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

dummy_en_count = 0
stubs_count = 0
bad_opts_count = 0
tokens_count = 0
roman_count = 0
devanagari_in_en_count = 0

tokens = ['VMeeKeosJe', 'jee jeer', 'iees<', 'Keue', 'ceC[ue', 'liKee', 'f]जियाउद्दीन', 'GJe&Meer', 'kas<eeieej', 'Je<e', 'cetti&yeW', 'nimi<e', 'ka<e', 'G<ee']
roman_patterns = [r'List\s*[-–—]\s*घघ', r'\bdhgh\b', r'\bghgh\b', r'\bGhaV\b', r'\bGhgh\b', r'List\s*[-–—]\s*ghgh', r'\(घघ्घ\)', r'\(घघ\)', r'\(घV\)', r'\(घव\)', r'\(Ghh\)', r'\(Ggg\)', r'\(dhV\)']

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []
        exp_en = q.get('explanationEn') or ''
        exp_hi = q.get('explanationHi') or ''
        q_en = q.get('questionTextEn') or ''
        q_hi = q.get('questionTextHi') or ''

        # 1. Dummy English options
        oe_norm = [o.strip().upper().rstrip('.') for o in opts_en]
        if oe_norm in [['(A)', '(B)', '(C)', '(D)'], ['A', 'B', 'C', 'D']]:
            dummy_en_count += 1
            print(f"Dummy EN Opts: {qid} -> {opts_en}")

        # 2. Stub/Wrapper explanations
        if any(k in exp_en or k in exp_hi for k in ['[Solution:', 'Correct option is (', 'विकल्प ँ', 'option is (ँ)', 'उ.I.C. Lect. Eam']):
            stubs_count += 1
            print(f"Stub Explanation: {qid} -> En: {exp_en[:50]} | Hi: {exp_hi[:50]}")

        # 3. Bad options
        has_bad = False
        for o in opts_en:
            if re.search(r'\(Option\s+[A-D]\)', o, re.I) or o.strip() in ['1 je', 'Group No.', 'guf number']:
                has_bad = True
        for o in opts_hi:
            if re.search(r'\(विकल्प\s+[A-Dँ]\)', o) or o.strip() in ['1 व']:
                has_bad = True
        if has_bad:
            bad_opts_count += 1
            print(f"Bad Opts: {qid} -> En: {opts_en} | Hi: {opts_hi}")

        # 4. Devanagari in English
        all_en = ' '.join([q_en, exp_en] + opts_en)
        if re.search(r'[\u0900-\u097F]', all_en):
            devanagari_in_en_count += 1
            print(f"Devanagari in EN: {qid} -> {re.findall(r'[\u0900-\u097F]+', all_en)}")

        # 5. Tokens
        all_text = ' '.join([q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi)
        for t in tokens:
            if t in all_text:
                tokens_count += 1
                print(f"Token found: {qid} -> {t}")

        # 6. Roman
        for rp in roman_patterns:
            if re.search(rp, all_text):
                roman_count += 1
                print(f"Roman found: {qid} -> {rp}")

print("==================================================")
print(f"Total Dummy EN Options: {dummy_en_count}")
print(f"Total Stubs / Wrappers / Vikalp ँ: {stubs_count}")
print(f"Total Bad Options: {bad_opts_count}")
print(f"Total Devanagari in English: {devanagari_in_en_count}")
print(f"Total Specific Tokens: {tokens_count}")
print(f"Total Corrupted Roman: {roman_count}")
print("==================================================")
