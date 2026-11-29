import json
import os
import glob
import re

ROOT = "tests/gate"

# 5 Gate streams
gate_dirs = ['gate_cs', 'gate_cy', 'gate_da', 'gate_ma', 'gate_ph']

files_with_issues = []

def check_latex_balance(text):
    if not isinstance(text, str): return []
    issues = []
    # Check unbalanced $
    # Strip escaped dollars first
    cleaned = text.replace('\\$', '')
    cleaned = re.sub(r'\$\$[^\$]+\$\$', '', cleaned)
    cleaned = re.sub(r'\$[^\$]+\$', '', cleaned)
    if '$' in cleaned:
        issues.append("Unbalanced $ or $$")

    # Check unbalanced {} inside math
    # Safe extraction of math blocks, ignoring escaped dollars
    no_esc_dollars = text.replace('\\$', 'X')
    math_blocks = re.findall(r'\$\$([^\$]+)\$\$', no_esc_dollars) + re.findall(r'\$([^\$]+)\$', no_esc_dollars)
    for block in math_blocks:
        b = block.replace('\\{', '').replace('\\}', '')
        if b.count('{') != b.count('}'):
            issues.append(f"Unbalanced {{}} in math block: {block[:30]}")
    return issues

for d in gate_dirs:
    for fp in glob.glob(os.path.join(ROOT, d, "**/*.json"), recursive=True):
        try:
            with open(fp, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            files_with_issues.append((fp, f"JSON Error: {e}"))
            continue

        # Leftover Hindi keys
        for k in ['titleHi', 'subtitleHi']:
            if k in data:
                files_with_issues.append((fp, f"Leftover top-level Hindi key: {k}"))

        q_count = 0
        total_marks = 0

        for q in data.get('questions', []):
            q_count += 1
            qid = q.get('questionId', str(q_count))

            # Leftover Hindi keys
            for k in ['questionTextHi', 'explanationHi', 'optionsHi']:
                if k in q:
                    files_with_issues.append((fp, f"Leftover Hindi key {k} in {qid}"))

            # Valid natMin/natMax
            if q.get('questionType') == 'NAT':
                nmin = q.get('natMin')
                nmax = q.get('natMax')
                if nmin is None or nmax is None or not isinstance(nmin, (int, float)) or not isinstance(nmax, (int, float)):
                    files_with_issues.append((fp, f"Invalid natMin/natMax in {qid}: {nmin} to {nmax}"))

            total_marks += q.get('positiveMarks', 0.0)

            # Raw control chars and Latex balance
            fields = [q.get('questionTextEn', ''), q.get('explanationEn', '')] + (q.get('optionsEn') or [])
            for f in fields:
                if not isinstance(f, str): continue
                if re.search(r'[\x08\x09\x0c\x0d]', f):
                    files_with_issues.append((fp, f"Raw control char in {qid}: {repr(f[:50])}"))
                b_issues = check_latex_balance(f)
                if b_issues:
                    for iss in b_issues:
                        files_with_issues.append((fp, f"LaTeX issue in {qid}: {iss}"))

        # Verify total questions and max marks
        if 'full_mocks' in fp or 'pyq' in fp:
            if q_count != 65:
                files_with_issues.append((fp, f"Expected 65 Qs, got {q_count}"))
            if abs(total_marks - 100.0) > 0.1:
                files_with_issues.append((fp, f"Expected 100 marks, got {total_marks}"))
        elif 'topic_tests' in fp:
            if q_count != 20:
                files_with_issues.append((fp, f"Expected 20 Qs, got {q_count}"))
            if abs(total_marks - 30.0) > 0.1:
                files_with_issues.append((fp, f"Expected 30 marks, got {total_marks}"))

print(f"Validation finished. Found {len(files_with_issues)} issues:")
for issue in files_with_issues:
    print(f"  {issue[0]}: {issue[1]}")
