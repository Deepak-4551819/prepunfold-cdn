import json

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

unique_qs = {}
for s in stubs:
    q_hi = s.get('questionTextHi', '').strip()
    if q_hi not in unique_qs:
        unique_qs[q_hi] = {
            'qids': [s['questionId']],
            'questionTextHi': q_hi,
            'questionTextEn': s.get('questionTextEn', '').strip(),
            'optionsHi': s.get('optionsHi', []),
            'optionsEn': s.get('optionsEn', []),
            'correctOption': s.get('correctOption', ''),
            'explanationHi': s.get('explanationHi', ''),
            'explanationEn': s.get('explanationEn', '')
        }
    else:
        unique_qs[q_hi]['qids'].append(s['questionId'])

items = list(unique_qs.values())
print(f"Total unique questions: {len(items)}")

with open('scripts/unique_stubs_666.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, indent=2)

print("Saved to scripts/unique_stubs_666.json")
