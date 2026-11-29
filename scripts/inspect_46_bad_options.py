import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

bad_qs = []
seen_qids = set()

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        has_tag = any(re.search(r'\(Option\s+[A-D]\)', o, re.I) for o in opts_en)
        has_vikalp = any(re.search(r'\(विकल्प\s+[A-Dँ]\)', o) for o in opts_hi)
        has_broken_frag = any(re.match(r'^(?:Group No\.|1 je|guf number)$', o.strip(), re.I) for o in opts_en)

        if (has_tag or has_vikalp or has_broken_frag) and qid not in seen_qids:
            seen_qids.add(qid)
            bad_qs.append(q)

print(f"Total unique bad option questions: {len(bad_qs)}")
with open('scripts/bad_options_46.json', 'w', encoding='utf-8') as f:
    json.dump(bad_qs, f, ensure_ascii=False, indent=2)
print("Saved to scripts/bad_options_46.json")
