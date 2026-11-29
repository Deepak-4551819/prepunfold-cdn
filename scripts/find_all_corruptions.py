import glob
import json
import re

topic_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/topic_tests/*.json'))
mock_files = sorted(glob.glob('tests/teaching/tgt_pgt_history/full_mocks/*.json'))
all_files = topic_files + mock_files

roman_matches = []
mojibake_tokens_found = []
stub_wrapper_matches = []
dummy_opt_matches = []

# Broader Chanakya ASCII patterns
# Characters: <, >, $, &, ~, `, [, ], {, }, ^ in English or Hindi words
# Or common Chanakya syllables
CHANAKYA_PATTERNS = [
    r'\b[A-Za-z]+[<>\$#%&][A-Za-z]*\b',
    r'\b[A-Za-z]*[<>\$#%&][A-Za-z]+\b',
    r'\bVMee\w*\b',
    r'\bjee\s+jeer\b',
    r'\biees<[^\s]*',
    r'\bKeue\b',
    r'\bceC\[ue\b',
    r'\bliKee\s+gya\b',
    r'f\][^\s]+',
    r'\b[a-zA-Z]{2,}[\u0900-\u097F]',
    r'[\u0900-\u097F][a-zA-Z]{2,}',
    r'\b[A-Za-z]+(?:\'[A-Za-z]+)?\s*-\s*[A-Za-z]+[<>\$#%&]',
    r'Û|Ú|Ù|Ö|Õ|Ø|ò|ó|ô|õ|ö|÷|ø|ù|ú|û|ü|ý|þ|ÿ|æ|ç|è|é|ê|ë|ì|í|î|ï|ð|ñ|œ',
]
CHANAKYA_RE = re.compile('|'.join(CHANAKYA_PATTERNS))

# Roman numeral patterns
ROMAN_RE = re.compile(
    r'(?:List\s*[-–—]\s*(?:घघ|घ|घध|Ddh|Ghagh|ghgh|dhgh|GhaV|HH|D)\b|'
    r'\(घघ्घ\)|\(घघघ्घ\)|\(घघ्ध\)|\(घुघ्घ\)|\(घृघ\)|\(घ्V\)|\(घ्घ्घ\)|\(घ्घ\)|\(घघ\)|\(घव\)|\(घV\)|\(घ\)|\(ग्न\)|\(ग्ग्ग\)|\(ग्ग\)|\(ग\)\s+[A-Za-z]|'
    r'\bdhgh\b|\bghghgh\b|\bGhgh\b|\bghgh\b|\bDhV\b|\bGhaV\b|'
    r'[- ]घ्?V\b|[- ]घ्घ्घ\b|[- ]घ्घ\b|[- ]घ\b|'
    r'List\s*[-–—]\s*[-–—]|List\s*[-–—]\s*IV्|List\s*[-–—]\s*I्|List\s*[-–—]\s*II्|List\s*[-–—]\s*III्|'
    r'सूची-[I\dIVX]+्|II्|I्)'
)

for fp in all_files:
    with open(fp, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for q in data.get('questions', []):
        qid = q.get('questionId')
        opts_en = q.get('optionsEn') or []
        opts_hi = q.get('optionsHi') or []
        exp_en = q.get('explanationEn') or ''
        exp_hi = q.get('explanationHi') or ''
        q_en = q.get('questionTextEn') or ''
        q_hi = q.get('questionTextHi') or ''

        # 1. Dummy English Options
        if [o.strip().upper() for o in opts_en] in [['(A)', '(B)', '(C)', '(D)'], ['A', 'B', 'C', 'D'], ['(A)', '(B)', '(C)', '(D).']]:
            dummy_opt_matches.append((qid, fp))

        # 2. Stub-wrapper explanations
        is_stub = False
        for exp in [exp_en, exp_hi]:
            if any(w in exp for w in ['[Solution:', 'Correct option is (', 'विकल्प ँ', 'option is (ँ)', 'विकल्प (ँ)']):
                is_stub = True
            if re.search(r'^[A-Za-z\u0900-\u097F\s\.,\d\(\)/–\-—\|]{1,80}$', exp.strip()):
                if any(tag in exp for tag in ['Lect.', 'Exam', 'PGT', 'TGT', 'NET', 'UPPCS', 'RPSC', 'GIC', 'उ.I.C', 'Edel']):
                    is_stub = True
        if is_stub:
            stub_wrapper_matches.append((qid, fp))

        # 3. Roman numerals
        all_text = ' '.join([q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi)
        m_rom = ROMAN_RE.findall(all_text)
        if m_rom:
            roman_matches.append((qid, m_rom, fp))

        # 4. Mojibake tokens
        # Exclude legitimate math like $...$
        text_no_math = re.sub(r'\$[^\$]+\$', '', all_text)
        m_chan = CHANAKYA_RE.findall(text_no_math)
        if m_chan:
            mojibake_tokens_found.append((qid, m_chan[:5], fp))

print(f'1. Dummy English Options: {len(dummy_opt_matches)}')
print(f'2. Stub-Wrapper Explanations: {len(stub_wrapper_matches)}')
print(f'3. Roman Numeral Matches: {len(roman_matches)}')
for r in roman_matches[:10]:
    print('  ', r)
print(f'4. Mojibake / Chanakya Matches: {len(mojibake_tokens_found)}')
for m in mojibake_tokens_found[:10]:
    print('  ', m)
