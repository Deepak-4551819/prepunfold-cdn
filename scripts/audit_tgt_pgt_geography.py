import os
import sys
import glob
import json
import re

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CTRL_CHAR_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')

EXAM_TAG_ONLY_RE = re.compile(
    r'^(?:(?:UP|NTA|UGC|NET|JRF|TGT|PGT|GIC|GDC|LT|RPSC|KVS|NVS|DSSSB|UKPSC|MPPSC|HPSC|BPSC|CGPSC|Grade|Lect|Exam|Shift|Paper|Assistant|Prof|Geography|History|,|\.|\s|\d|-|/|\(|\)|\||;|–|—|उत्तर|व्याख्या)+)$',
    re.IGNORECASE
)

# Extended Mojibake regex matching Latin-1 / Chanakya / OCR corruptions
EXTENDED_MOJIBAKE_RE = re.compile(
    r'[À-ÖØ-öø-ÿ¡¢£¤¥¦§¨ª«¬®¯²³´µ¶¸¹º»¿\ufffd‰Åë«ÛÙÚÜÝÞß]'
)

KNOWN_MOJIBAKE_SUBSTRINGS = [
    'Ûeej', 'ceOÙe', 'Jem$e', 'jeJeer', 'ÛebnttodeW', 'िbOe', 'Mióer', 'miuee', 'ÛeeJeu',
    '#es$e', 'Ú$e', 'Oece&', 'keâ', 'mLe', 'kegâ', 'eqm', 'efm', 'cew$', 'Õee', 'Õe',
    'Øee', 'Øe', 'Deew', 'Dees', 'Dee', 'F&', 'Gâ', 'Sâ', 'Heâ', 'òe', 'Ée', 'Üe', 'Íe',
    'Îe', 'Ïe', 'óe', 'vOe', 'vOeer', 'vOee', 'अøीका', 'øंस', 'केन्õ', 'समुõी', 'पाf§मी',
    'बÌड', 'बÇजील', 'आन्धÇ', 'गोलाæ', 'विÅुत', '«ह', 'Âf°', 'द्वाrप', 'fद्ए', 'I्घ'
]

# Regex for @ or ^ inside words
AT_CARET_IN_WORDS_RE = re.compile(r'@[a-zA-Z\u0900-\u097F]|[a-zA-Z\u0900-\u097F]@|\^')

# Regex for Hindi Roman numeral garbles
HINDI_ROMAN_GARBLE_RE = re.compile(
    r'(?:List\s*[-–]\s*D\b|List\s*[-–]\s*घ\b|List\s*[-–]\s*घ्घ\b|List\s*[-–]\s*Oh\b|List\s*[-–]\s*DhV\b|\(घghgh\)|\(घ्घ्घ\)|\(dhgh\)|ghgh\b|dhgh\b|GhaV\b|List\s+D\b|List\s+GHG\b|List\s+Ddh\b|List\s+GG\b|घ\.\s|घ्घ\.\s|घ्न्\.\s|घ्I\b|Dhh\.\s|Ghghgh\b|ghghgh\b|Ghaghgh\b|Ghgh\b|Ghagh\b|ghhV\b|ghghv\b|घ्घ|घ्न्|ग्ग|ग्न|ध्ज्ूग्द्ह)'
)

# Option hack suffix regex \s\([A-D]\)$
FAKE_OPTION_SUFFIX_RE = re.compile(r'\s\([A-D]\)$')

# Dangling option ending regex
DANGLING_OPT_RE = re.compile(r'(?:\s+(?:and|और|एवं)|\s+\&)\s*$', re.IGNORECASE)

TRUNCATED_OPT_PATTERNS = [
    re.compile(r'^(?:only|केवल|\d+\s+and|\d+\s+एवं|of\s+[A-D])$', re.IGNORECASE)
]

WRAPPER_STRINGS = ['[Solution:', 'Correct option is (', 'विकल्प ँ', 'option is (ँ)', 'उ.I.C. Lect. Eam']

def check_unbalanced_dollars(fields):
    for f in fields:
        if not f or '$' not in f:
            continue
        cleaned = re.sub(r'\$[A-Za-z0-9_{}\\\-\s\^]+\$', '', f)
        if '$' in cleaned:
            return True
    return False

def has_mojibake(fields):
    for text in fields:
        if not text:
            continue
        if EXTENDED_MOJIBAKE_RE.search(text):
            return True
        for s in KNOWN_MOJIBAKE_SUBSTRINGS:
            if s in text:
                return True
    return False

def is_stub_or_wrapper_explanation(expl_en, expl_hi):
    for w in WRAPPER_STRINGS:
        if w in expl_en or w in expl_hi:
            return True
    for expl in [expl_en, expl_hi]:
        if not expl or not expl.strip():
            return True
        cleaned = expl.strip()
        if len(cleaned) < 8:
            return True
        if len(cleaned) < 80 and EXAM_TAG_ONLY_RE.match(cleaned):
            return True
    return False

def has_devanagari_in_english(fields_en):
    for f in fields_en:
        if not f:
            continue
        if DEVANAGARI_RE.search(f):
            return True
    return False

def is_dummy_options(opts_en):
    if not opts_en:
        return False
    norm = [o.strip().upper().rstrip('.') for o in opts_en]
    return norm in [['(A)', '(B)', '(C)', '(D)'], ['A', 'B', 'C', 'D']]

def has_bad_options(options):
    if not options or len(options) < 4:
        return True
    opts_clean = [o.strip().lower() for o in options]
    if len(set(opts_clean)) < len(opts_clean):
        return True
    for o in options:
        o_clean = o.strip()
        for pat in TRUNCATED_OPT_PATTERNS:
            if pat.match(o_clean):
                return True
        if re.search(r'\(Option\s+[A-D]\)', o_clean, re.I) or o_clean in ['1 je', 'Group No.', 'guf number']:
            return True
        if re.search(r'\(विकल्प\s+[A-Dँ]\)', o_clean) or o_clean in ['1 व']:
            return True
    return False

def check_mirror_keys_desync(q):
    pairs = [
        ('questionTextEn', 'question_en'),
        ('questionTextHi', 'question_hi'),
        ('explanationEn', 'explanation_en'),
        ('explanationHi', 'explanation_hi'),
        ('optionsEn', 'options_en'),
        ('optionsHi', 'options_hi'),
    ]
    for c_key, s_key in pairs:
        c_val = q.get(c_key)
        s_val = q.get(s_key)
        if c_val != s_val:
            return True
    return False

def audit_question(q):
    issues = []

    q_en = (q.get('questionTextEn') or '').strip()
    q_hi = (q.get('questionTextHi') or '').strip()
    exp_en = (q.get('explanationEn') or '').strip()
    exp_hi = (q.get('explanationHi') or '').strip()
    opts_en = q.get('optionsEn') or []
    opts_hi = q.get('optionsHi') or []

    all_fields = [q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi
    en_fields = [q_en, exp_en] + opts_en

    # 0. Empty question text
    if not q_en or not q_hi:
        issues.append("empty_question_text")

    # 1. Dummy options
    if is_dummy_options(opts_en):
        issues.append("dummy_options")

    # 2. Stub or wrapper explanations
    if is_stub_or_wrapper_explanation(exp_en, exp_hi):
        issues.append("stub_explanation")

    # 3. Fake option suffix hacks \s\([A-D]\)$
    if any(FAKE_OPTION_SUFFIX_RE.search(o) for o in (opts_en + opts_hi)):
        issues.append("fake_option_suffix")

    # 4. @ or ^ in words
    if any(AT_CARET_IN_WORDS_RE.search(f) for f in all_fields):
        issues.append("at_or_caret_in_words")

    # 5. Hindi / English Roman numeral garbles
    if any(HINDI_ROMAN_GARBLE_RE.search(f) for f in all_fields):
        issues.append("hindi_roman_garble")

    # 6. Extended Mojibake
    if has_mojibake(all_fields):
        issues.append("extended_mojibake")

    # 7. Devanagari in English fields
    if has_devanagari_in_english(en_fields):
        issues.append("devanagari_in_en")

    # 8. Bad options (truncated, duplicate, corrupted option labels)
    if has_bad_options(opts_en) or has_bad_options(opts_hi):
        issues.append("bad_options")

    # 9. Unbalanced $
    if check_unbalanced_dollars(all_fields):
        issues.append("unbalanced_dollars")

    # 10. Control chars
    all_text = ' '.join(all_fields)
    if CTRL_CHAR_RE.search(all_text):
        issues.append("control_chars")

    # 11. Mirror keys desynchronization
    if check_mirror_keys_desync(q):
        issues.append("mirror_keys_desync")

    # 12. Leftover (ँ) labels
    if re.search(r'\(ँ\)', all_text):
        issues.append("chandrabindu_b")

    # 13. Dangling option endings
    if any(DANGLING_OPT_RE.search(o.strip()) for o in (opts_en + opts_hi) if isinstance(o, str)):
        issues.append("dangling_options")

    return issues

def run_audit(target_root="tests/teaching/tgt_pgt_geography", export_jsonl="scripts/tgt_pgt_geo_needs_repair.jsonl"):
    json_files = sorted(glob.glob(os.path.join(target_root, "**/*.json"), recursive=True))
    if not json_files:
        json_files = sorted(glob.glob(os.path.join(target_root, "*.json")))

    total_questions = 0
    flagged_questions = 0
    repair_records = []
    file_summary = []

    cat_counts = {
        "empty_question_text": 0,
        "dummy_options": 0,
        "stub_explanation": 0,
        "fake_option_suffix": 0,
        "at_or_caret_in_words": 0,
        "hindi_roman_garble": 0,
        "extended_mojibake": 0,
        "devanagari_in_en": 0,
        "bad_options": 0,
        "unbalanced_dollars": 0,
        "control_chars": 0,
        "mirror_keys_desync": 0,
        "chandrabindu_b": 0,
        "dangling_options": 0
    }

    for fp in json_files:
        fname = os.path.basename(fp)
        with open(fp, 'r', encoding='utf-8') as f:
            data = json.load(f)

        questions = data.get('questions', [])
        f_total = len(questions)
        f_flagged = 0

        for q in questions:
            total_questions += 1
            issues = audit_question(q)
            if issues:
                flagged_questions += 1
                f_flagged += 1
                for iss in issues:
                    cat_counts[iss] += 1
                repair_records.append({
                    "file": os.path.relpath(fp, ".").replace("\\", "/"),
                    "questionId": q.get("questionId") or q.get("id"),
                    "questionNumber": q.get("questionNumber"),
                    "issues": issues,
                    "question": q
                })

        file_summary.append((fname, f_total, f_flagged))

    if export_jsonl:
        os.makedirs(os.path.dirname(export_jsonl), exist_ok=True)
        with open(export_jsonl, 'w', encoding='utf-8') as jf:
            for rec in repair_records:
                jf.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"Exported {len(repair_records)} questions needing repair to {export_jsonl}")

    return file_summary, cat_counts, total_questions, flagged_questions

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "tests/teaching/tgt_pgt_geography"
    out_jl = sys.argv[2] if len(sys.argv) > 2 else "scripts/tgt_pgt_geo_needs_repair.jsonl"
    f_sum, cats, tot_q, flag_q = run_audit(target, out_jl)

    print("\n" + "="*70)
    print(f"STRICT AUDIT SUMMARY: {target}")
    print("="*70)
    print(f"Total Questions: {tot_q}")
    print(f"Flagged Questions: {flag_q} ({flag_q/max(1, tot_q)*100:.1f}%)")
    print("-" * 70)
    for c_name, count in cats.items():
        print(f"  {c_name:25s}: {count:5d} Qs")
    print("="*70)
    print(f"{'Filename':45s} | {'Total':5s} | {'Flagged':7s} | {'Clean %':7s}")
    print("-" * 70)
    for fname, tot, flg in f_sum:
        clean_pct = ((tot - flg) / max(1, tot)) * 100
        print(f"{fname:45s} | {tot:5d} | {flg:7d} | {clean_pct:6.1f}%")
    print("="*70)
