import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

stub_questions = []

EXAM_TAG_STUB = re.compile(
    r'^(?:(?:UP|U\.P\.|G\.I\.C|GIC|PGT|TGT|NVS|KVS|DSSSB|UGC|NET|JRF|RPSC|UKPSC|MPPSC|School|College|Lect|Exam|Paper|June|Dec|Nov|April|May|Set|वर्ष|परीक्षा|इतिहास|प्रवक्ता|द्वितीय|प्रथम|तृतीय|प्रश्न|पत्र|खण्ड|सत्र|उ\.I\.C\.|उ\.P\.C\.|P\.G\.T\.|T\.G\.T\.|U\.G\.C\.)[\s\.,\-\/–—\(\)\d\u0900-\u097FIVXLCDMivxlcdm]*)+$',
    re.IGNORECASE
)

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        exp_en = (q.get('explanationEn') or '').strip()
        exp_hi = (q.get('explanationHi') or '').strip()

        # Check conditions:
        # 1. contains "[Solution:" or "Correct option is ("
        # 2. contains "विकल्प ँ" or "option is (ँ)"
        # 3. is exam tag stub (short, or matches regex, or empty)
        c1 = ('[Solution:' in exp_en or 'Correct option is (' in exp_en or
              '[Solution:' in exp_hi or 'Correct option is (' in exp_hi)
        c2 = ('विकल्प ँ' in exp_hi or 'option is (ँ)' in exp_en.lower() or 'विकल्प ँ' in exp_en)
        c3 = (len(exp_en) == 0 or len(exp_hi) == 0 or
              EXAM_TAG_STUB.match(exp_en) is not None or
              EXAM_TAG_STUB.match(exp_hi) is not None)

        if c1 or c2 or c3:
            stub_questions.append({
                'questionId': qid,
                'filePath': fp,
                'c1_wrapper': c1,
                'c2_vikalp': c2,
                'c3_stub': c3,
                'questionTextEn': q.get('questionTextEn', ''),
                'questionTextHi': q.get('questionTextHi', ''),
                'optionsEn': q.get('optionsEn', []),
                'optionsHi': q.get('optionsHi', []),
                'correctOption': q.get('correctOption', ''),
                'explanationEn': exp_en,
                'explanationHi': exp_hi
            })

print(f'Total questions flagged: {len(stub_questions)}')
# Count unique question texts / IDs
unique_q_texts = set(x['questionTextEn'] for x in stub_questions)
print(f'Unique questionTextEn count: {len(unique_q_texts)}')

# Sample first 5
for item in stub_questions[:5]:
    print('-----------------------------------------')
    print(f"ID: {item['questionId']} | File: {item['filePath']}")
    print(f"C1={item['c1_wrapper']}, C2={item['c2_vikalp']}, C3={item['c3_stub']}")
    print(f"ExpEn: {item['explanationEn'][:80]}")
    print(f"ExpHi: {item['explanationHi'][:80]}")
