import json
import glob
import re
import os

ROOT = "tests/gate"

# 1. Remove False [Diagram required] from gate_cy and gate_da
for d_path in ['gate_cy', 'gate_da']:
    for fp in glob.glob(os.path.join(ROOT, d_path, "**/*.json"), recursive=True):
        with open(fp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        changed = False
        for q in d.get('questions', []):
            if q.get('questionTextEn') and '[Diagram required' in q['questionTextEn']:
                q['questionTextEn'] = re.sub(r'\s*\[Diagram required[^\]]*\]', '', q['questionTextEn'])
                changed = True
            if q.get('explanationEn') and '[Diagram required' in q['explanationEn']:
                q['explanationEn'] = re.sub(r'\s*\[Diagram required[^\]]*\]', '', q['explanationEn'])
                changed = True
        if changed:
            with open(fp, 'w', encoding='utf-8') as out:
                json.dump(d, out, ensure_ascii=False, indent=2)

# 2. Add [Diagram required] to figure-dependent untagged PYQs in cs, ph, ma
for d_path in ['gate_cs', 'gate_ph', 'gate_ma']:
    for fp in glob.glob(os.path.join(ROOT, d_path, "pyq/*.json")):
        with open(fp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        changed = False
        for q in d.get('questions', []):
            text = q.get('questionTextEn', '') + ' ' + ' '.join(q.get('optionsEn', []))

            # Identify figure-dependent questions
            if re.search(r'(in the figure|shown below|the figure|shown in figure|the given figure|circuit shown|the following graph|following figure|diagram shows|shown in the graph)', text, re.I):
                if '[Diagram required' not in q.get('questionTextEn', '') and not re.search(r'\\begin\{(pmatrix|bmatrix|cases|tabular|array)\}', text):
                    qnum = q.get('questionNumber') or q.get('q_number') or 0
                    q['questionTextEn'] = q.get('questionTextEn', '') + f'\n\n[Diagram required - Q.{int(qnum):02d}]'
                    changed = True
        if changed:
            with open(fp, 'w', encoding='utf-8') as out:
                json.dump(d, out, ensure_ascii=False, indent=2)
