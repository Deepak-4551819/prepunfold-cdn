import glob
import json
import re
from collections import Counter

files = glob.glob('tests/teaching/tgt_pgt_history/**/*.json')
matched_reasons = Counter()

MOJIBAKE_CHARS = set('ÛÚÙÖÕØòóôõö÷øùúûüýþÿæçèéêëìíîïðñœ')
MIXED_WORD_RE = re.compile(r'[a-zA-Z]+[\u0900-\u097F]+|[\u0900-\u097F]+[a-zA-Z]+')

for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        all_fields = [
            q.get('questionTextEn', ''), q.get('questionTextHi', ''),
            q.get('explanationEn', ''), q.get('explanationHi', '')
        ] + q.get('optionsEn', []) + q.get('optionsHi', [])

        for text in all_fields:
            if '\ufffd' in text:
                matched_reasons['ufffd'] += 1
            for c in MOJIBAKE_CHARS:
                if c in text:
                    matched_reasons[f'mojibake_char_{c}'] += 1
            text_no_math = re.sub(r'\$[^\$]+\$', '', text)
            words = text_no_math.split()
            for w in words:
                w_clean = re.sub(r'^[^\w]+|[^\w]+$', '', w)
                if MIXED_WORD_RE.search(w_clean):
                    matched_reasons[f'mixed_{w_clean}'] += 1

print('Top 40 reasons in has_mojibake:')
for r, c in matched_reasons.most_common(40):
    print(f'  {r:30s}: {c}')
