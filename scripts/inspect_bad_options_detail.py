import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

bad_opts_dict = {}

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        has_tag = any(re.search(r'\(Option\s+[A-D]\)', o, re.I) for o in opts_en)
        has_vikalp_opt = any(re.search(r'\(विकल्प\s+[A-Dँ]\)', o) for o in opts_hi)
        has_broken_frag = any(re.match(r'^(?:Group No\.|1 je|guf number)$', o.strip(), re.I) for o in opts_en)

        if has_tag or has_vikalp_opt or has_broken_frag:
            # key by questionTextEn or questionTextHi to see unique underlying questions
            q_text = q.get('questionTextEn', '').strip()
            if q_text not in bad_opts_dict:
                bad_opts_dict[q_text] = []
            bad_opts_dict[q_text].append((qid, opts_en, opts_hi, q.get('correctOption'), q.get('explanationEn'), q.get('explanationHi'), fp))

print(f'Total unique questions with bad options: {len(bad_opts_dict)}')
for i, (qtext, instances) in enumerate(bad_opts_dict.items(), 1):
    print(f'[{i}] Q: {qtext[:80]}...')
    qids = [x[0] for x in instances]
    print(f'    Instances ({len(instances)}): {qids}')
    print(f'    En: {instances[0][1]}')
    print(f'    Hi: {instances[0][2]}')
    print(f'    Corr: {instances[0][3]}')
    print(f'    ExpEn: {instances[0][4][:80] if instances[0][4] else None}')
    print(f'    ExpHi: {instances[0][5][:80] if instances[0][5] else None}')
    print('-'*60)
