import json
import glob
import re

for d_path in ['gate_cs', 'gate_ph', 'gate_ma']:
    files = glob.glob(f'tests/gate/{d_path}/pyq/*.json')
    count = 0
    for fp in files:
        with open(fp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        for q in d['questions']:
            text = q.get('questionTextEn', '') + ' ' + ' '.join(q.get('optionsEn', []))
            if re.search(r'(in the figure|shown below|the figure|shown in figure|the given figure|circuit shown|the following graph|following figure|diagram shows|shown in the graph)', text, re.I):
                if '[Diagram required' not in text and not re.search(r'\\begin\{(pmatrix|bmatrix|cases|tabular|array)\}', text):
                    count += 1
                    print(f"{fp} Q{q.get('questionNumber')}")
    print(f'{d_path} has {count} figure-dependent untagged Qs\n')
