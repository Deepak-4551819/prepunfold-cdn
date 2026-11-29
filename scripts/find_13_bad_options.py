import glob
import json

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

bad_options_questions = []

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []

        # Check duplicates in English or Hindi
        en_clean = [o.strip() for o in opts_en]
        hi_clean = [o.strip() for o in opts_hi]

        reason = None
        if len(en_clean) != 4 or len(hi_clean) != 4:
            reason = f'Length not 4 (En: {len(en_clean)}, Hi: {len(hi_clean)})'
        elif len(set(en_clean)) < 4:
            reason = f'Duplicate in En: {en_clean}'
        elif len(set(hi_clean)) < 4:
            reason = f'Duplicate in Hi: {hi_clean}'
        elif any(o in ['Only', 'केवल', '1 and', '2 and', '3 and', '4 and', 'of A', 'of B', 'of C', 'of D'] for o in en_clean):
            reason = f'Truncated in En: {en_clean}'
        elif any(o in ['Only', 'केवल', '1 और', '2 और', '3 और', '4 और'] for o in hi_clean):
            reason = f'Truncated in Hi: {hi_clean}'

        if reason:
            bad_options_questions.append((qid, reason, fp))

print(f'Total bad options questions: {len(bad_options_questions)}')
for qid, reason, fp in bad_options_questions:
    print(f'  {qid}: {reason}')
