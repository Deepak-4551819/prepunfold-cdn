import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

targets = {}

CHANAKYA_TOKENS = [
    'VMeeKeosJe', 'jee jeer', 'iees<', 'Keue', 'ceC[ue', 'liKee gya', 'f]ज',
    'GJe&Meer', 'kas<eeieej', 'Je<e', 'cetti&yeW', 'nimi<e', 'ka<e', 'n<e',
    'G<ee', 'ieo&bhuuue', 'je<', 'dhgh', 'ghgh', 'GhaV', 'List - घघ', 'List - ghgh'
]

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
        all_text = ' '.join([q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi)

        issues = []

        # 1. Dummy English Options
        if [o.strip().upper() for o in opts_en] in [['(A)', '(B)', '(C)', '(D)'], ['A', 'B', 'C', 'D'], ['(A)', '(B)', '(C)', '(D).']]:
            issues.append('dummy_en_options')

        # 2. Stub-wrapper explanations & vikalp b
        has_wrapper = any(w in exp_en or w in exp_hi for w in ['[Solution:', 'Correct option is ('])
        has_vikalp_b = any(w in exp_en or w in exp_hi for w in ['विकल्प ँ', 'option is (ँ)', 'विकल्प (ँ)'])
        is_tag_stub = False
        for exp in [exp_en, exp_hi]:
            if re.search(r'^[A-Za-z\u0900-\u097F\s\.,\d\(\)/–\-—\|]{1,80}$', exp.strip()):
                if any(tag in exp for tag in ['Lect.', 'Exam', 'PGT', 'TGT', 'NET', 'UPPCS', 'RPSC', 'GIC', 'उ.I.C', 'Edel']):
                    is_tag_stub = True
        if has_wrapper: issues.append('stub_wrapper')
        if has_vikalp_b: issues.append('vikalp_b')
        if is_tag_stub: issues.append('exam_tag_stub')

        # 3. Bad options (option tags or broken fragments)
        has_tag = any(re.search(r'\(Option\s+[A-D]\)', o, re.I) for o in opts_en)
        has_vikalp_opt = any(re.search(r'\(विकल्प\s+[A-Dँ]\)', o) for o in opts_hi)
        has_broken_frag = any(re.match(r'^(?:Group No\.|1 je|guf number)$', o.strip(), re.I) for o in opts_en)
        if has_tag or has_vikalp_opt or has_broken_frag:
            issues.append('bad_options')

        # 4. Chanakya tokens or mixed words
        for tok in CHANAKYA_TOKENS:
            if tok in all_text:
                issues.append(f'chanakya:{tok}')
        clean_no_math = re.sub(r'\$[^\$]+\$', '', all_text)
        for w in clean_no_math.split():
            w_c = re.sub(r'^[^\w\u0900-\u097F]+|[^\w\u0900-\u097F]+$', '', w)
            if re.search(r'[a-zA-Z]{2,}[\u0900-\u097F]|[\u0900-\u097F][a-zA-Z]{2,}', w_c):
                issues.append(f'mixed:{w_c}')

        if issues:
            if qid not in targets:
                targets[qid] = {
                    'questionId': qid,
                    'file': fp.replace('\\', '/'),
                    'issues': sorted(list(set(issues))),
                    'question': q
                }

print(f'Total unique questions needing repair: {len(targets)}')
from collections import Counter
counts = Counter()
for t in targets.values():
    for iss in t['issues']:
        category = iss.split(':')[0]
        counts[category] += 1
for k, v in counts.items():
    print(f'  {k}: {v}')
