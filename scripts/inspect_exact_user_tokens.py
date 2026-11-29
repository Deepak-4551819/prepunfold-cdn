import glob
import json

all_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json')) + sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
tokens = ['VMeeKeosJe', 'jee jeer', 'iees<', 'Keue', 'ceC[ue', 'liKee', 'f]जियाउद्दीन', 'GJe&Meer', 'kas<eeieej', 'Je<e', 'cetti&yeW', 'nimi<e', 'ka<e', 'G<ee', 'ghgh']

found = []
for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        d = json.load(f)
    for q in d.get('questions', []):
        qid = q.get('questionId')
        for k in ['questionTextEn', 'questionTextHi', 'explanationEn', 'explanationHi', 'optionsEn', 'optionsHi']:
            val = q.get(k)
            val_str = ' '.join(val) if isinstance(val, list) else (val or '')
            for t in tokens:
                if t in val_str:
                    found.append((t, qid, k, val_str))

print(f'Total occurrences: {len(found)}')
for t, qid, k, s in found[:40]:
    idx = s.find(t)
    start = max(0, idx - 40)
    end = min(len(s), idx + len(t) + 40)
    snippet = s[start:end].replace('\n', ' ')
    print(f'{t:15} | {qid} [{k}] -> ...{snippet}...')
