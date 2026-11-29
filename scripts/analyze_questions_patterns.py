import json
from collections import Counter
import re

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

rulers = Counter()
terms = Counter()
question_types = Counter()

RULER_KEYWORDS = [
    'अशोक', 'चन्द्रगुप्त', 'कनिष्क', 'समुद्रगुप्त', 'हर्षवर्धन',
    'इल्तुतमिश', 'बलबन', 'अलाउद्दीन', 'मुहम्मद बिन तुगलक', 'फिरोज शाह', 'सिकंदर लोदी', 'इब्राहिम लोदी',
    'बाबर', 'हुमायूँ', 'अकबर', 'जहाँगीर', 'शाहजहाँ', 'औरंगजेब', 'शेरशाह',
    'शिवाजी', 'कृष्णदेवराय', 'देवराय',
    'गाँधी', 'नेहरू', 'तिलक', 'गोखले', 'भगत सिंह', 'सुभाष चन्द्र बोस',
    'लॉर्ड कर्जन', 'लॉर्ड डलहौजी', 'लॉर्ड वेलेजली', 'लॉर्ड कार्नवालिस', 'लॉर्ड रिपन'
]

for s in stubs:
    q_hi = s['questionTextHi']
    q_en = s['questionTextEn']

    found_ruler = False
    for r in RULER_KEYWORDS:
        if r in q_hi:
            rulers[r] += 1
            found_ruler = True

    if 'पुस्तक' in q_hi or 'लेखक' in q_hi or 'रचयिता' in q_hi or 'ग्रंथ' in q_hi or 'author' in q_en.lower() or 'book' in q_en.lower():
        question_types['books_and_authors'] += 1
    elif 'सूची' in q_hi or 'Match' in q_en or 'सुमेलित' in q_hi:
        question_types['match_lists'] += 1
    elif 'कालानुक्रम' in q_hi or 'chronological' in q_en.lower():
        question_types['chronology'] += 1
    elif 'कहाँ' in q_hi or 'where' in q_en.lower() or 'स्थान' in q_hi:
        question_types['places_and_sites'] += 1
    elif 'कब' in q_hi or 'when' in q_en.lower() or 'वर्ष' in q_hi or 'year' in q_en.lower() or 'तिथि' in q_hi:
        question_types['dates_and_years'] += 1
    elif 'विभाग' in q_hi or 'अधिकारी' in q_hi or 'कर' in q_hi or 'प्रशासन' in q_hi or 'officer' in q_en.lower() or 'department' in q_en.lower():
        question_types['administration_and_terms'] += 1
    else:
        question_types['general_factual'] += 1

print("Question types distribution:")
for qt, c in question_types.most_common():
    print(f"  {qt:30}: {c}")

print("\nTop historical rulers/figures mentioned:")
for r, c in rulers.most_common(20):
    print(f"  {r:20}: {c}")
