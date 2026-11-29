import glob
import json
import re
from collections import Counter

files = glob.glob('tests/teaching/tgt_pgt_history/**/*.json')
lig_chars = set('‰»¢Â„£«ÅöÖñëœ')
found = Counter()

for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        text = ' '.join([q.get('questionTextHi', ''), q.get('explanationHi', '')] + q.get('optionsHi', []))
        for token in text.split():
            if any(c in lig_chars for c in token):
                found[token] += 1

print('Total tokens with ligatures in Hindi:', len(found))
print('Top 50:')
for tok, cnt in found.most_common(50):
    print(f'  {tok:25s}: {cnt}')
