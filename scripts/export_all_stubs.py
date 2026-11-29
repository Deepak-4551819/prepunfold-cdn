import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

stubs_by_qid = {}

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

        # Check if explanation is just an exam tag stub
        clean_exp = re.sub(r'\[Solution:\s*', '', exp_hi)
        clean_exp = re.sub(r'The correct answer is option.*?\.\s*', '', clean_exp, flags=re.I)
        clean_exp = re.sub(r'प्रश्न का सही उत्तर विकल्प.*?\.\s*', '', clean_exp)
        clean_exp = re.sub(r'This is based on.*?\.\s*', '', clean_exp)
        clean_exp = re.sub(r'यह ऐतिहासिक स्रोतों.*?\.\s*', '', clean_exp)
        clean_exp = clean_exp.strip(' ]\n\r\t')

        is_exam_stub = False
        if len(clean_exp) < 40 and any(tag in clean_exp for tag in ['Exam', 'Lect', 'PGT', 'TGT', 'GIC', 'UGC', 'NET', 'SET', 'RPSC', 'UPPCS', 'Paper', 'वर्ष', 'परीक्षा', 'उ.I.C.', 'Edल']):
            is_exam_stub = True
        if len(exp_en) == 0 or len(exp_hi) == 0:
            is_exam_stub = True

        if is_wrapper or is_vikalp or is_exam_stub:
            stubs_by_qid[qid] = {
                'questionId': qid,
                'filePath': fp,
                'is_wrapper': is_wrapper,
                'is_vikalp': is_vikalp,
                'is_exam_stub': is_exam_stub,
                'questionTextEn': q.get('questionTextEn', ''),
                'questionTextHi': q.get('questionTextHi', ''),
                'optionsEn': q.get('optionsEn', []),
                'optionsHi': q.get('optionsHi', []),
                'correctOption': q.get('correctOption', ''),
                'explanationEn': exp_en,
                'explanationHi': exp_hi
            }

print(f"Total unique questions with stub/wrapper/vikalp: {len(stubs_by_qid)}")
with open('scripts/all_stubs_to_fix.json', 'w', encoding='utf-8') as f:
    json.dump(list(stubs_by_qid.values()), f, ensure_ascii=False, indent=2)
print("Saved to scripts/all_stubs_to_fix.json")
