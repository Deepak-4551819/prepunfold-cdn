import glob
import json
import re
from collections import Counter

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

tokens = ['VMeeKeosJe', 'jee jeer', 'iees<', 'Keue', 'ceC[ue', 'liKee', 'f]', 'dhgh', 'ghgh', 'GhaV', 'List - घघ', 'List - ghgh']
matched_tokens = Counter()
mixed_words = Counter()
bad_options_list = []
roman_list = []

TRUNCATED_OPT_PATTERNS = [
    re.compile(r'^(?:only|केवल|3 and|1 and|2 and|4 and|1 एवं|2 एवं|3 एवं|4 एवं|of A|of B|of C|of D|1 only|2 only|3 only|4 only|केवल 1|केवल 2|केवल 3|केवल 4)$', re.IGNORECASE)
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

        # Check bad options
        has_bad = False
        for opts in [opts_en, opts_hi]:
            if len(opts) != 4 or len(set(o.strip() for o in opts)) < len(opts):
                has_bad = True
            for o in opts:
                for pat in TRUNCATED_OPT_PATTERNS:
                    if pat.match(o.strip()):
                        has_bad = True
        if has_bad:
            bad_options_list.append((qid, opts_en, opts_hi))

        # Check Roman
        for r_pat in [r'List\s*-\s*घघ', r'\bdhgh\b', r'\bghgh\b', r'\bGhaV\b', r'\bGhgh\b', r'List\s*-\s*ghgh', r'List\s*-\s*Ghgh']:
            if re.search(r_pat, all_text):
                roman_list.append((qid, r_pat))

        # Check specific tokens
        for t in ['VMeeKeosJe', 'jee jeer', 'iees<', 'Keue', 'ceC[ue', 'liKee', 'f]']:
            if t in all_text:
                matched_tokens[t] += 1

        # Check mixed
        clean_no_math = re.sub(r'\$[^\$]+\$', '', all_text)
        for w in clean_no_math.split():
            w_c = re.sub(r'^[^\w\u0900-\u097F]+|[^\w\u0900-\u097F]+$', '', w)
            if re.search(r'[a-zA-Z]{2,}[\u0900-\u097F]|[\u0900-\u097F][a-zA-Z]{2,}', w_c):
                mixed_words[w_c] += 1

print(f'Bad options count: {len(bad_options_list)}')
for qid, oe, oh in bad_options_list:
    print(f'  BAD OPT: {qid} | EN: {oe} | HI: {oh}')

print(f'Roman count: {len(roman_list)}')
for qid, pat in roman_list:
    print(f'  ROMAN: {qid} | {pat}')

print('Matched tokens:', matched_tokens)
print(f'Mixed words total occurrences: {sum(mixed_words.values())}')
print('Top mixed words:', mixed_words.most_common(30))
