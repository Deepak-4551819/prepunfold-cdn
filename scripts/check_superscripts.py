import json
import glob
import re

files = [
    'gate_cs_pyq_2022.json', 'gate_cs_pyq_2023.json', 'gate_cs_pyq_2024_set1.json',
    'gate_cs_pyq_2024_set2.json', 'gate_cs_pyq_2025_set2.json', 'gate_cs_pyq_2026_set1.json',
    'gate_cs_pyq_2026_set2.json'
]

for fp in files:
    try:
        with open('tests/gate/gate_cs/pyq/' + fp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        for q in d['questions']:
            text = q.get('questionTextEn', '') + ' ' + ' '.join(q.get('optionsEn', []))
            m = re.findall(r'\b(?:10[0-9]{2,}|2[0-9]{2,})\b', text)
            if m:
                print(f"{fp} Q{q['questionNumber']}: {m}")
    except Exception as e:
        print(e)
