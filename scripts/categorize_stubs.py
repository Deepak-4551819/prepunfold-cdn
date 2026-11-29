import json
from collections import defaultdict

with open('scripts/all_stubs_to_fix.json', 'r', encoding='utf-8') as f:
    stubs = json.load(f)

by_topic = defaultdict(list)
for s in stubs:
    qid = s['questionId']
    prefix = '_'.join(qid.split('_')[:4])
    by_topic[prefix].append(s)

print(f"Total topics: {len(by_topic)}")
for t, q_list in sorted(by_topic.items(), key=lambda x: len(x[1]), reverse=True):
    print(f"  {t:45}: {len(q_list)} questions")
