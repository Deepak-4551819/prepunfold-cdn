import json
import random

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

# Sample 10 across different chapters
sample_indices = [5, 25, 80, 150, 250, 350, 450, 550, 650, 750]
sample = [stubs[i] for i in sample_indices if i < len(stubs)]

for s in sample:
    qid = s['questionId']
    corr = s['correctOption']
    c_idx = ord(corr) - ord('A')
    o_en = s['optionsEn'][c_idx] if 0 <= c_idx < len(s['optionsEn']) else ''
    o_hi = s['optionsHi'][c_idx] if 0 <= c_idx < len(s['optionsHi']) else ''
    q_en = s['questionTextEn']
    q_hi = s['questionTextHi']

    print('='*60)
    print(f"ID: {qid} | Ans: {corr}")
    print(f"Q_EN: {q_en}")
    print(f"Q_HI: {q_hi}")
    print(f"Ans_EN: {o_en}")
    print(f"Ans_HI: {o_hi}")
