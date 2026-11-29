import os
import sys
import glob
import json
import re

# Set stdout to utf-8
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CTRL_CHAR_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')

# Common stub patterns in explanation
EXAM_TAG_ONLY_RE = re.compile(
    r'^(?:(?:UP|NTA|UGC|NET|JRF|TGT|PGT|GIC|GDC|LT|RPSC|KVS|NVS|DSSSB|UKPSC|MPPSC|HPSC|BPSC|CGPSC|Grade|Lect|Exam|Shift|Paper|Assistant|Prof|History|,|\.|\s|\d|-|/|\(|\)|\||;|–|—|उत्तर|व्याख्या)+)$',
    re.IGNORECASE
)

MOJIBAKE_CHARS = set('ÛÚÙÖÕØòóôõö÷øùúûüýþÿæçèéêëìíîïðñœ')
MIXED_WORD_RE = re.compile(r'[a-zA-Z]+[\u0900-\u097F]+|[\u0900-\u097F]+[a-zA-Z]+')

KNOWN_MOJIBAKE_SUBSTRINGS = [
    'Ûeej', 'ceOÙe', 'Jem$e', 'jeJeer', 'ÛebnttodeW', 'िbOe', 'Mióer', 'miuee', 'ÛeeJeu',
    '#es$e', 'Ú$e', 'Oece&', 'keâ', 'mLe', 'mle', 'kegâ', 'eqm', 'efm', 'cew$', 'Õee', 'Õe',
    'Øee', 'Øe', 'Deew', 'Dees', 'Dee', 'F&', 'Gâ', 'Sâ', 'Heâ', 'òe', 'Ée', 'Üe', 'Íe',
    'Îe', 'Ïe', 'óe', 'vOe', 'vOeer', 'vOee'
]

SPECIFIC_TOKENS = [
    'VMeeKeosJe', 'jee jeer', 'iees<"', 'iees<', 'Keue', 'ceC[ue', 'liKee',
    'f]जियाउद्दीन', 'GJe&Meer', 'kas<eeieej', 'Je<e', 'cetti&yeW', 'nimi<e',
    'ka<e', 'G<ee', 'sikebâoj ueesoer', 'Jekiue', 'ofJesjer', 'ceguuee MeerjeR'
]

ROMAN_CORRUPT_RE = re.compile(
    r'(?:List\s*-\s*घघ|\(घघ|\(dhgh|ghgh|\bGhaV\b)'
)

LEFTOVER_CHANDRABINDU_RE = re.compile(r'\(ँ\)')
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
        if '\ufffd' in text:
            return True
        if any(c in MOJIBAKE_CHARS for c in text):
            return True
        for s in KNOWN_MOJIBAKE_SUBSTRINGS:
            if s in text:
                return True
        for st in SPECIFIC_TOKENS:
            if st in text:
                return True
        # Check mixed Latin+Devanagari words (outside LaTeX math)
        text_no_math = re.sub(r'\$[^\$]+\$', '', text)
        words = text_no_math.split()
        for w in words:
            w_clean = re.sub(r'^[^\w]+|[^\w]+$', '', w)
            if MIXED_WORD_RE.search(w_clean):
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
    opts_clean = [o.strip() for o in options]
    if len(set(opts_clean)) < len(opts_clean):
        return True
    for o in opts_clean:
        for pat in TRUNCATED_OPT_PATTERNS:
            if pat.match(o):
                return True
        if re.search(r'\(Option\s+[A-D]\)', o, re.I) or o.strip() in ['1 je', 'Group No.', 'guf number']:
            return True
        if re.search(r'\(विकल्प\s+[A-Dँ]\)', o) or o.strip() in ['1 व']:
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

    q_en = q.get('questionTextEn') or ''
    q_hi = q.get('questionTextHi') or ''
    exp_en = q.get('explanationEn') or ''
    exp_hi = q.get('explanationHi') or ''
    opts_en = q.get('optionsEn') or []
    opts_hi = q.get('optionsHi') or []

    all_fields = [q_en, q_hi, exp_en, exp_hi] + opts_en + opts_hi
    en_fields = [q_en, exp_en] + opts_en

    # 1. Dummy options
    if is_dummy_options(opts_en):
        issues.append("dummy_options")

    # 2. Stub or wrapper explanations
    if is_stub_or_wrapper_explanation(exp_en, exp_hi):
        issues.append("stub_explanation")

    # 3. Mojibake & specific tokens
    if has_mojibake(all_fields):
        issues.append("mojibake")

    # 4. Devanagari in English fields
    if has_devanagari_in_english(en_fields):
        issues.append("devanagari_in_en")

    # 5. Bad options (truncated, duplicate, corrupted option labels)
    if has_bad_options(opts_en) or has_bad_options(opts_hi):
        issues.append("bad_options")

    # 6. Unbalanced $
    if check_unbalanced_dollars(all_fields):
        issues.append("unbalanced_dollars")

    # 7. Control chars
    all_text = ' '.join(all_fields)
    if CTRL_CHAR_RE.search(all_text):
        issues.append("control_chars")

    # 8. Corrupted Roman numerals
    if ROMAN_CORRUPT_RE.search(all_text):
        issues.append("corrupted_roman")

    # 9. Mirror keys desynchronization
    if check_mirror_keys_desync(q):
        issues.append("mirror_keys_desync")

    # 10. Leftover (ँ) labels
    if LEFTOVER_CHANDRABINDU_RE.search(all_text):
        issues.append("leftover_chandrabindu")

    # 11. Dangling option endings
    if any(DANGLING_OPT_RE.search(o.strip()) for o in (opts_en + opts_hi) if isinstance(o, str)):
        issues.append("dangling_options")

    return issues

def run_audit(target_root="tests/teaching/tgt_pgt_history", export_jsonl="scripts/tgt_pgt_needs_repair.jsonl"):
    json_files = sorted(glob.glob(os.path.join(target_root, "**/*.json"), recursive=True))
    if not json_files:
        json_files = sorted(glob.glob(os.path.join(target_root, "*.json")))

    total_questions = 0
    flagged_questions = 0
    repair_records = []
    file_summary = []

    cat_counts = {
        "dummy_options": 0,
        "stub_explanation": 0,
        "mojibake": 0,
        "devanagari_in_en": 0,
        "bad_options": 0,
        "unbalanced_dollars": 0,
        "control_chars": 0,
        "corrupted_roman": 0,
        "mirror_keys_desync": 0,
        "leftover_chandrabindu": 0,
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
    target = sys.argv[1] if len(sys.argv) > 1 else "tests/teaching/tgt_pgt_history"
    out_jl = sys.argv[2] if len(sys.argv) > 2 else "scripts/tgt_pgt_needs_repair.jsonl"
    f_sum, cats, tot_q, flag_q = run_audit(target, out_jl)

    print("\n" + "="*70)
    print(f"AUDIT SUMMARY: {target}")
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

    if flag_q > 0:
        print(f"\n[FAIL] Audit found {flag_q} flagged questions!")
        sys.exit(1)
    else:
        print("\n[SUCCESS] 100% CLEAN! 0 flagged questions across all files.")
        sys.exit(0)
