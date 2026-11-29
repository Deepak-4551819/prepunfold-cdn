import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

exact_bad_options = []

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        # Check if options have "(Option " or "(विकल्प " or broken words like "Group No." or "1 je" or "1 and"
        has_tag = any(re.search(r'\(Option\s+[A-D]\)', o, re.I) for o in opts_en)
        has_vikalp = any(re.search(r'\(विकल्प\s+[A-Dँ]\)', o) for o in opts_hi)
        has_broken_frag = any(re.match(r'^(?:Group No\.|1 je|guf number)$', o.strip(), re.I) for o in opts_en)

        if has_tag or has_vikalp or has_broken_frag:
            exact_bad_options.append((qid, opts_en, opts_hi, q.get('correctOption'), q.get('questionTextEn'), fp))

print(f'Total exact bad option questions: {len(exact_bad_options)}')
for qid, oe, oh, corr, qen, fp in exact_bad_options:
    print(f'=== {qid} (Corr: {corr}) ===')
    print('  Q:', qen[:100])
    print('  EN:', oe)
    print('  HI:', oh)
