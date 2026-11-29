import json

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

ch5_stubs = [s for s in stubs if 'ch05' in s['questionId']]
for i, s in enumerate(ch5_stubs[:20], 1):
    corr = s.get('correctOption', 'A')
    c_idx = ord(corr) - ord('A')
    c_hi = s['optionsHi'][c_idx] if 0 <= c_idx < len(s['optionsHi']) else '?'
    c_en = s['optionsEn'][c_idx] if 0 <= c_idx < len(s['optionsEn']) else '?'
    qid = s['questionId']
    q_hi = s['questionTextHi'].replace('\n', ' ')
    q_en = s['questionTextEn'].replace('\n', ' ')
    print(f"[{i:02d}] {qid} (Ans: {corr} -> {c_en} | {c_hi})")
    print(f"     Q_HI: {q_hi[:90]}")
    print(f"     Q_EN: {q_en[:90]}")
