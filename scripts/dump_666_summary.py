import json

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

with open('scripts/all_666_questions_summary.txt', 'w', encoding='utf-8') as out:
    for i, s in enumerate(stubs, 1):
        corr = s['correctOption']
        c_idx = ord(corr) - ord('A')
        o_hi = s['optionsHi'][c_idx] if 0 <= c_idx < len(s['optionsHi']) else '?'
        o_en = s['optionsEn'][c_idx] if 0 <= c_idx < len(s['optionsEn']) else '?'
        q_hi = s['questionTextHi'].replace('\n', ' ')
        q_en = s['questionTextEn'].replace('\n', ' ')
        qid = s['qids'][0]
        out.write(f"[{i:03d}] {qid} (Ans: {corr} -> {o_en} | {o_hi})\n")
        out.write(f"      Q_HI: {q_hi}\n")
        out.write(f"      Q_EN: {q_en}\n")
        out.write("\n")

print("Dumped 666 summary to scripts/all_666_questions_summary.txt")
