import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

wrapper_count = 0
vikalp_count = 0
exam_stub_count = 0
flagged = []

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        exp_en = (q.get('explanationEn') or '').strip()
        exp_hi = (q.get('explanationHi') or '').strip()

        is_wrapper = ('[Solution:' in exp_en or 'Correct option is (' in exp_en or
                      '[Solution:' in exp_hi or 'Correct option is (' in exp_hi)
        is_vikalp = ('विकल्प ँ' in exp_hi or 'option is (ँ)' in exp_en.lower() or 'विकल्प ँ' in exp_en)
        is_exam_stub = False

        # Check if explanation is just an exam tag or very short boilerplate
        clean_exp = re.sub(r'\[Solution:\s*', '', exp_hi)
        clean_exp = re.sub(r'The correct answer is option.*?\.\s*', '', clean_exp, flags=re.I)
        clean_exp = re.sub(r'प्रश्न का सही उत्तर विकल्प.*?\.\s*', '', clean_exp)
        clean_exp = re.sub(r'This is based on.*?\.\s*', '', clean_exp)
        clean_exp = re.sub(r'यह ऐतिहासिक स्रोतों.*?\.\s*', '', clean_exp)
        clean_exp = clean_exp.strip(' ]\n\r\t')

        # If clean_exp looks like "उ.I.C. Lect. Exam" or "PGT History, 2013" or empty
        if len(clean_exp) < 40 and any(tag in clean_exp for tag in ['Exam', 'Lect', 'PGT', 'TGT', 'GIC', 'UGC', 'NET', 'SET', 'RPSC', 'UPPCS', 'Paper', 'वर्ष', 'परीक्षा', 'उ.I.C.']):
            is_exam_stub = True

        if is_wrapper:
            wrapper_count += 1
        if is_vikalp:
            vikalp_count += 1
        if is_exam_stub:
            exam_stub_count += 1

        if is_wrapper or is_vikalp or is_exam_stub:
            flagged.append((qid, is_wrapper, is_vikalp, is_exam_stub, q))

print(f"Total flagged: {len(flagged)}")
print(f"  Wrappers: {wrapper_count}")
print(f"  Vikalp ँ: {vikalp_count}")
print(f"  Exam tag stubs: {exam_stub_count}")

# Print first 10
for qid, iw, iv, ies, q in flagged[:10]:
    print('='*50)
    print(f"ID: {qid} | wrap={iw}, vik={iv}, stub={ies}")
    print(f"Q_EN: {q.get('questionTextEn')[:80]}")
    print(f"EXP_EN: {q.get('explanationEn')}")
    print(f"EXP_HI: {q.get('explanationHi')}")
