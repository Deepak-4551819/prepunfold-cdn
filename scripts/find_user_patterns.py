import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

roman_matches = []
bad_opt_matches = []
chanakya_matches = []

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []
        exp_en = q.get('explanationEn') or ''
        exp_hi = q.get('explanationHi') or ''
        q_en = q.get('questionTextEn') or ''
        q_hi = q.get('questionTextHi') or ''
        all_text = ' '.join([q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi)

        # 1. Any घ / dhgh / ghgh in List or roman context
        # Check for any 'List -' or 'List-' or 'List' followed by non-Roman
        for m in re.finditer(r'(?:List\s*[-–—]\s*[^I\d\n\r\s\(\)A-Za-z]|List\s*[-–—]\s*(?:dhgh|ghgh|GhaV|घघ|घ|घध|Ddh|Ghagh)|[\(\s](?:dhgh|ghgh|ghghgh|GhaV)[\)\s]|[\(\s](?:घघ्घ|घघघ्घ|घघ्ध|घुघ्घ|घृघ|घ्V|घ्घ्घ|घ्घ|घघ|घव|घV)[\)\s]|(?:I्|II्|III्|IV्))', all_text):
            roman_matches.append((qid, m.group(0), all_text[max(0, m.start()-20):m.end()+20]))

        # 2. Options check:
        # Are there options with only 1 or 2 words, or duplicate options, or trailing fragments?
        for label, opts in [('EN', opts_en), ('HI', opts_hi)]:
            cleaned = [o.strip() for o in opts]
            if len(set(cleaned)) < 4:
                bad_opt_matches.append((qid, f'{label} has duplicates', opts))
            for o in cleaned:
                # Truncated fragments like "and", "or", "Only", "of A", "1 and", "3 and"
                if re.match(r'^(?:and|or|Only|केवल|of A|of B|of C|of D|\d+\s*(?:and|or|एवं|और)|and\s*\d+)$', o, re.IGNORECASE):
                    bad_opt_matches.append((qid, f'{label} truncated opt: {o}', opts))
                elif len(o) <= 2 and o not in ['1', '2', '3', '4', 'A', 'B', 'C', 'D', 'I', 'II', 'IV', 'VI', 'एक', 'दो', 'का', 'में', 'से', 'हा', 'ना', 'हाँ', 'नहीं'] and not o.isdigit():
                    bad_opt_matches.append((qid, f'{label} short opt: {o}', opts))

        # 3. Known Chanakya tokens or ASCII patterns
        # Look for words with typical Walkman-Chanakya sequences
        for m in re.finditer(r'\b(?:[A-Za-z]+[<>\$#%&]{1,}[A-Za-z]*|[A-Za-z]*[<>\$#%&]{1,}[A-Za-z]+|VMee[A-Za-z]*|jee\s+jeer|iees<[^\s]*|Keue|ceC\[ue|liKee\s+gya|f\][^\s]+)\b', all_text):
            chanakya_matches.append((qid, m.group(0)))

print(f'Roman matches: {len(roman_matches)}')
for r in roman_matches[:15]:
    print(' ', r)

print(f'Bad opt matches: {len(bad_opt_matches)}')
for b in bad_opt_matches[:15]:
    print(' ', b)

print(f'Chanakya matches: {len(chanakya_matches)}')
for c in chanakya_matches[:25]:
    print(' ', c)
