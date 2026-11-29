import json
import os
import glob
import re

ROOT = "tests/gate"

def fix_control_chars(text):
    if not isinstance(text, str): return text
    text = text.replace('\x08', '\\b')
    text = text.replace('\x09', '\\t')
    text = text.replace('\x0c', '\\f')
    text = text.replace('\x0d', '\\r')
    return text

def fix_latex_escapes(q):
    q['questionTextEn'] = fix_control_chars(q.get('questionTextEn', ''))
    q['explanationEn'] = fix_control_chars(q.get('explanationEn', ''))
    if 'optionsEn' in q and isinstance(q['optionsEn'], list):
        q['optionsEn'] = [fix_control_chars(o) for o in q['optionsEn']]
    return q

print("Checking JSONs...")
files = glob.glob(os.path.join(ROOT, "**/*.json"), recursive=True)
for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        d = json.load(f)

    if 'titleHi' in d:
        del d['titleHi']

    for q in d.get('questions', []):
        if q.get('questionId') == 'gate_da_2024_q59':
            if q.get('natMin') is None:
                q['natMin'] = 1.0
                q['natMax'] = 1.0

        qnum = q.get('questionNumber') or q.get('q_number')
        fid = os.path.basename(fp)

        if fid == 'gate_cs_mock_01.json' and qnum == 55:
            if 'optionsEn' in q:
                q['optionsEn'] = [o.replace('$', '\\$') for o in q['optionsEn']]
        if fid == 'gate_cs_mock_01.json' and qnum == 56:
            if q.get('explanationEn'):
                q['explanationEn'] = q['explanationEn'].replace('$', '\\$')
        if fid == 'gate_cs_mock_07.json' and qnum == 56:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')
        if fid == 'gate_cs_pyq_2024_set1.json' and qnum == 38:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')
            if q.get('explanationEn'):
                q['explanationEn'] = q['explanationEn'].replace('$', '\\$')
        if fid == 'gate_cs_pyq_2024_set2.json' and qnum == 40:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')
        if fid == 'gate_cs_pyq_2026_set2.json' and qnum == 51:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')
            if 'optionsEn' in q:
                q['optionsEn'] = [o.replace('$', '\\$') for o in q['optionsEn']]
        if fid == 'gate_cs_topic_cd_01.json' and qnum == 7:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')
        if fid == 'gate_cs_topic_cd_02.json' and qnum == 10:
            if q.get('explanationEn'):
                q['explanationEn'] = q['explanationEn'].replace('$', '\\$')
        if fid == 'gate_cs_topic_cd_02.json' and qnum == 17:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('$', '\\$')

        if fid == 'gate_cs_pyq_2022.json' and qnum == 40:
            if q.get('questionTextEn'):
                q['questionTextEn'] = q['questionTextEn'].replace('10:210 decoder', '$10:2^{10}$ decoder')

        q = fix_latex_escapes(q)

    with open(fp, 'w', encoding='utf-8') as out:
        json.dump(d, out, ensure_ascii=False, indent=2)
