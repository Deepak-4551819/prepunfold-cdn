import json
import glob
import re

fixes = {
    "jam_cy_2026_q34": [
        ("optionsEn", 3, lambda s: s.replace(r"\text{O}^+}]", r"\text{O}^+]")),
    ],
    "gate_ph_mock_10_q47": [
        ("optionsEn", 3, lambda s: s.replace("\x07pprox", r"\approx")),
    ],
    "gate_ph_mock_01_q47": [
        ("explanationEn", None, lambda s: s.replace(r"\lambdabar", r"\bar{\lambda}")),
    ],
    "gate_ma_2026_q10": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{_____ cm}", r"\text{\_\_\_\_\_ cm}")),
    ],
    "gate_da_2025_q32": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{__________}", r"\text{\_\_\_\_\_\_\_\_\_\_}")),
    ],
    "gate_da_2025_q60": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{__________}", r"\text{\_\_\_\_\_\_\_\_\_\_}")),
    ],
    "gate_da_2024_q60": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{________}", r"\text{\_\_\_\_\_\_\_\_}")),
    ],
    "gate_cy_2026_q10": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{_____ cm}", r"\text{\_\_\_\_\_ cm}")),
    ],
    "gate_cy_mock_04_q04": [
        ("questionTextEn", None, lambda s: s.replace(r"\text{_____}", r"\text{\_\_\_\_\_}")),
    ]
}

def global_regex_fix(text):
    if not isinstance(text, str):
        return text
    # Fix \,^\circ to \,{}^\circ
    text = re.sub(r'\\,\^\\circ', r'\\,{}^\\circ', text)
    # Fix \text{___} unescaped underscores
    # Using a replacer function for \text{...}
    def replacer(match):
        content = match.group(1)
        if '_' in content:
            # We don't want to double escape
            # Just replace unescaped _ with \_
            content = re.sub(r'(?<!\\)_', r'\_', content)
        return f"\\text{{{content}}}"
    text = re.sub(r'\\text{([^{}]+)}', replacer, text)
    return text

files = glob.glob("tests/**/*.json", recursive=True)
for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except:
            continue
    changed = False
    for q in data.get('questions', []):
        qid = q.get('questionId')

        # Apply global regex fixes
        for field in ['questionTextEn', 'explanationEn']:
            if field in q:
                old_val = q[field]
                new_val = global_regex_fix(old_val)
                if old_val != new_val:
                    q[field] = new_val
                    changed = True

        if 'optionsEn' in q:
            opts = q['optionsEn']
            for i in range(len(opts)):
                old_val = opts[i]
                new_val = global_regex_fix(old_val)
                if old_val != new_val:
                    opts[i] = new_val
                    changed = True

        # Apply specific fixes
        if qid in fixes:
            for field, idx, func in fixes[qid]:
                if idx is not None:
                    arr = q.get(field, [])
                    if idx < len(arr):
                        old_val = arr[idx]
                        new_val = func(old_val)
                        if old_val != new_val:
                            arr[idx] = new_val
                            changed = True
                else:
                    if field in q:
                        old_val = q[field]
                        new_val = func(old_val)
                        if old_val != new_val:
                            q[field] = new_val
                            changed = True
    if changed:
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"Updated {file}")
