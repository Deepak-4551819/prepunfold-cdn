import json
from collections import defaultdict

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

# Group by chapter prefix
by_chapter = defaultdict(list)
for item in items:
    qid = item['qids'][0]
    parts = qid.split('_')
    # e.g. tgt_pgt_hist_ch05
    ch = '_'.join(parts[:4])
    by_chapter[ch].append(item)

for ch, q_list in sorted(by_chapter.items()):
    print(f"=== {ch} ({len(q_list)} questions) ===")
    for q in q_list[:3]:
        corr = q['correctOption']
        c_idx = ord(corr) - ord('A')
        ans = q['optionsHi'][c_idx] if 0 <= c_idx < len(q['optionsHi']) else '?'
        q_hi = q['questionTextHi'].replace('\n', ' ')[:75]
        print(f"  {q['qids'][0]}: {q_hi} -> Ans: {ans}")
