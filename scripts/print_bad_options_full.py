import json

with open('scripts/bad_options_46.json', 'r', encoding='utf-8') as f:
    qs = json.load(f)

for i, q in enumerate(qs, 1):
    qid = q.get('questionId')
    corr = q.get('correctOption')
    q_en = q.get('questionTextEn', '').replace('\n', ' ')
    q_hi = q.get('questionTextHi', '').replace('\n', ' ')
    oe = q.get('optionsEn')
    oh = q.get('optionsHi')
    exp_hi = q.get('explanationHi', '').replace('\n', ' ')[:100]
    print(f"[{i:02d}] {qid} (Ans: {corr})")
    print(f"     Q_HI: {q_hi[:80]}")
    print(f"     Q_EN: {q_en[:80]}")
    print(f"     O_HI: {oh}")
    print(f"     O_EN: {oe}")
    print(f"     EXP : {exp_hi}")
    print()
