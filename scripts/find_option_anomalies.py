import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

anomalies = []

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        reasons = []

        # Check for "(Option " or "(विकल्प "
        for o in opts_en:
            if re.search(r'\(Option\s+[A-D]\)', o, re.I):
                reasons.append(f'En has option tag: {o}')
        for o in opts_hi:
            if re.search(r'\(विकल्प\s+[A-Dँ]\)', o):
                reasons.append(f'Hi has option tag: {o}')

        # Check for identical words in all 4 options
        # E.g. ['guf number', 'guf number...', ...]
        words_en = [set(o.lower().split()) for o in opts_en]
        if words_en and len(words_en) == 4:
            common = set.intersection(*words_en)
            if len(common) >= 2 and all(len(o.split()) <= 4 for o in opts_en):
                reasons.append(f'En suspicious repetition: {opts_en}')

        # Check for dummy labels
        if [o.strip().upper() for o in opts_en] in [['(A)', '(B)', '(C)', '(D)'], ['A', 'B', 'C', 'D'], ['(A)', '(B)', '(C)', '(D).']]:
            reasons.append('En dummy A, B, C, D')

        # Check for broken combination options: e.g. "1 and" or "2 and"
        for o in opts_en:
            if re.match(r'^[1-4]\s+and$', o.strip(), re.I):
                reasons.append(f'En broken combo: {o}')
        for o in opts_hi:
            if re.match(r'^[1-4]\s+(?:और|तथा|एवं)$', o.strip()):
                reasons.append(f'Hi broken combo: {o}')

        # Check for "of A" or "of B" in options
        for o in opts_en:
            if re.match(r'^of\s+[A-D]$', o.strip(), re.I):
                reasons.append(f'En of A: {o}')

        if reasons:
            anomalies.append((qid, reasons, opts_en, opts_hi, fp))

print(f'Total anomalies found: {len(anomalies)}')
for qid, res, oe, oh, fp in anomalies[:30]:
    print(f'  {qid}: {res}')
