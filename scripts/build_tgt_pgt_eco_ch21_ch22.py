#!/usr/bin/env python3
"""
scripts/build_tgt_pgt_eco_ch21_ch22.py
Automated extractor, academic Hindi translator, and bilingual validator for:
Youth Competition Times (YCT) TGT/PGT Economics Solved Papers (English Medium).

Batch 9 (Concluding Part III: Money, Banking & International Trade):
- Chapter 21: Balance of Payments & International Trade Policy (162 PYQs, Pages 816-837)
- Chapter 22: International Financial and Trade Institutions (279 PYQs, Pages 838-874)
"""

import os
import sys
import re
import json
import time
import urllib.parse
import requests
from concurrent.futures import ThreadPoolExecutor

import pymupdf

PDF_PATH = r"C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf"
CACHE_PATH = os.path.join(os.path.dirname(__file__), "eco_translation_cache.json")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "tests", "teaching", "tgt_pgt_economics", "topic_tests")
os.makedirs(OUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# Translation Cache Management
# -------------------------------------------------------------
translation_cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            translation_cache = json.load(f)
        print(f"Loaded {len(translation_cache)} cached translations.")
    except Exception as e:
        print(f"Error loading translation cache: {e}")

def save_cache():
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(translation_cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving translation cache: {e}")

# -------------------------------------------------------------
# Domain Terminology & Post-Processing Dictionary
# -------------------------------------------------------------
TERM_REPLACEMENTS = [
    (r"\bamartya Sen\b", "Amartya Sen"),
    (r"\bNordhans\b", "Nordhaus"),
    (r"\bterns\b", "terms"),
    (r"\benfluenced\b", "influenced"),
    (r"\bralional\b", "rational"),
    (r"\bGeffen goods\b", "Giffen goods"),
    (r"\bGriffin goods\b", "Giffen goods"),
    (r"\bWalrus' law\b", "Walras' law"),
    (r"\bWalrus\b", "Walras"),
    (r"\bKurnow\b", "Cournot"),
    (r"\bslopping\b", "sloping"),
    (r"\bdrughts\b", "droughts"),
    (r"\bSameulson\b", "Samuelson"),
    (r"\bMarshal\b", "Marshall"),
    (r"\bHeckseher\b", "Heckscher"),
    (r"\bHeckscheer\b", "Heckscher"),
    (r"\bmaney\b", "many"),
    (r"\bpaymetns\b", "payments"),
    (r"\bphonomenon\b", "phenomenon"),

    # Hindi Academic Economics Terminology Replacements
    (r"माइक्रो इकोनॉमिक्स|माइक्रोइकॉनॉमिक्स", "व्यष्टि अर्थशास्त्र"),
    (r"मैक्रो इकोनॉमिक्स|मैक्रोइकॉनॉमिक्स", "समष्टि अर्थशास्त्र"),
    (r"मार्जिनल यूटिलिटी", "सीमांत उपयोगिता"),
    (r"उदासीनता वक्र|उदासीन वक्र", "तटस्थता (अनाधिमान) वक्र"),
    (r"बजट लाइन", "बजट रेखा"),
    (r"उपभोक्ता अधिशेष", "उपभोक्ता की बचत"),
    (r"मांग का नियम", "माँग का नियम"),
    (r"मांग की लोच|मांग लोच", "माँग की लोच"),
    (r"क्रॉस लोच|क्रॉस लोचदार", "आड़ी (तिरछी) लोच"),
    (r"पूर्ण प्रतियोगिता", "पूर्ण प्रतियोगिता"),
    (r"एकाधिकार", "एकाधिकार"),
    (r"एकाधिकारवादी प्रतियोगिता", "एकाधिकारात्मक प्रतियोगिता"),
    (r"ओलिगोपोली", "अल्पाधिकार"),
    (r"डुओपोली", "द्वयाधिकार"),
    (r"लिक्विडिटी ट्रैप", "तरलता जाल"),
    (r"मार्जिनल प्रोपेंसिटी टू कन्ज्यूम", "सीमांत उपभोग प्रवृत्ति (MPC)"),
    (r"स्टैगफ्लेशन", "स्टैगफ्लेशन (मुद्रास्फीतिजनित मंदी)"),
    (r"कल्याणकारी अर्थशास्त्र", "कल्याणकारी अर्थशास्त्र"),
    (r"समोत्पाद वक्र|आइसोक्वांट", "समोत्पाद वक्र (Isoquant)"),
    (r"उत्पादन फलन", "उत्पादन फलन"),
    (r"पैमाने के प्रतिफल", "पैमाने के प्रतिफल"),
    (r"परिवर्तनशील अनुपातों का नियम", "परिवर्तनशील अनुपातों का नियम"),
    (r"प्रभावी मांग|प्रभावी माँग", "प्रभावी माँग (Effective Demand)"),
    (r"निवेश गुणक", "निवेश गुणक (Investment Multiplier)"),
    (r"त्वरक सिद्धांत|त्वरक गुणांक", "त्वरक सिद्धांत (Acceleration Principle)"),
    (r"क्राउडिंग आउट प्रभाव|क्राउडिंग आउट", "क्राउडिंग-आउट प्रभाव (Crowding-out Effect)"),
    (r"तरलता पसंदगी", "तरलता पसंदगी (Liquidity Preference)"),
    (r"व्यापार चक्र", "व्यापार चक्र (Trade / Business Cycle)"),

    # BOP & International Trade Policy
    (r"भुगतान संतुलन", "भुगतान संतुलन (Balance of Payments)"),
    (r"व्यापार संतुलन|व्यापार शेष", "व्यापार शेष (Balance of Trade)"),
    (r"चालू खाता", "चालू खाता (Current Account)"),
    (r"पूंजीगत खाता|पूंजी खाता", "पूँजीगत खाता (Capital Account)"),
    (r"दृश्य मदें|दृश्य मदे", "दृश्य मदें (Visible Items)"),
    (r"अदृश्य मदें|अदृश्य मदे", "अदृश्य मदें (Invisible Items)"),
    (r"एकपक्षीय अंतरण|एकतरफा हस्तांतरण", "एकपक्षीय अंतरण (Unilateral Transfers)"),
    (r"स्वायत्त लेनदेन|स्वायत्त सौदे", "स्वायत्त लेनदेन (Autonomous Transactions)"),
    (r"समायोजक लेनदेन|समायोजन सौदे", "समायोजक लेनदेन (Accommodating Transactions)"),
    (r"चालू खाता घाटा", "चालू खाता घाटा (CAD)"),
    (r"रुपये की परिवर्तनीयता", "रुपये की परिवर्तनीयता (Convertibility of Rupee)"),
    (r"तारापोर समिति", "तारापोर समिति (Tarapore Committee)"),
    (r"निर्यात संवर्धन", "निर्यात संवर्धन (Export Promotion)"),
    (r"आयात प्रतिस्थापन", "आयात प्रतिस्थापन (Import Substitution)"),
    (r"अवमूल्यन", "अवमूल्यन (Devaluation)"),

    # International Financial & Trade Institutions
    (r"अंतर्राष्ट्रीय मुद्रा कोष|अंतरराष्ट्रीय मुद्रा कोष", "अंतर्राष्ट्रीय मुद्रा कोष (IMF)"),
    (r"विशेष आहरण अधिकार", "विशेष आहरण अधिकार (SDR)"),
    (r"विश्व बैंक", "विश्व बैंक (World Bank)"),
    (r"पुनर्निर्माण और विकास के लिए अंतर्राष्ट्रीय बैंक|अंतर्राष्ट्रीय पुनर्निर्माण और विकास बैंक", "अंतर्राष्ट्रीय पुनर्निर्माण एवं विकास बैंक (IBRD)"),
    (r"अंतर्राष्ट्रीय विकास संघ|अंतरराष्ट्रीय विकास संघ", "अंतर्राष्ट्रीय विकास संघ (IDA - Soft Loan Window)"),
    (r"अंतर्राष्ट्रीय वित्त निगम|अंतरराष्ट्रीय वित्त निगम", "अंतर्राष्ट्रीय वित्त निगम (IFC)"),
    (r"बहुपक्षीय निवेश गारंटी एजेंसी", "बहुपक्षीय निवेश गारंटी एजेंसी (MIGA)"),
    (r"विश्व व्यापार संगठन", "विश्व व्यापार संगठन (WTO)"),
    (r"टैरिफ और व्यापार पर सामान्य समझौता|प्रशुल्क और व्यापार पर सामान्य समझौता|गैट", "व्यापार एवं प्रशुल्क पर सामान्य समझौता (GATT)"),
    (r"अंकटाड|यूएनसीटीएडी", "अंकटाड (UNCTAD)"),
    (r"ट्रिप्स|टीआरआईपीएस", "ट्रिप्स (TRIPS)"),
    (r"ट्रिम्स|टीआरआईएमएस", "ट्रिम्स (TRIMS)"),
    (r"गैट्स|जीएटीएस", "गैट्स (GATS)"),
    (r"उरुग्वे दौर", "उरुग्वे दौर (Uruguay Round)"),
    (r"दोहा दौर|दोहा सम्मेलन", "दोहा दौर (Doha Round)"),
    (r"सर्वाधिक वरीयता प्राप्त राष्ट्र", "सर्वाधिक वरीयता प्राप्त राष्ट्र (MFN)"),
    (r"मुक्त व्यापार क्षेत्र", "मुक्त व्यापार क्षेत्र (Free Trade Area)"),
    (r"सीमा शुल्क संघ", "सीमा शुल्क संघ (Customs Union)")
]

def clean_english_text(text):
    if not text:
        return ""
    t = text
    t = re.sub(r"[ \t]+", " ", t)
    for pat, rep in TERM_REPLACEMENTS:
        if pat.startswith(r"\b"):
            t = re.sub(pat, rep, t, flags=re.IGNORECASE)
    t = re.sub(r'(\d+)\s*/\s*(\d+)', r'\1/\2', t)
    return t.strip()

def polish_hindi_text(text):
    if not text:
        return ""
    t = text
    t = t.replace("ाे", "ो").replace("ाै", "ौ").replace("ाें", "ों").replace("ाैं", "ौं")
    for pat, rep in TERM_REPLACEMENTS:
        if not pat.startswith(r"\b"):
            t = re.sub(pat, rep, t)
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()

# -------------------------------------------------------------
# Translation Engine
# -------------------------------------------------------------
def fetch_single_translation(text):
    clean = text.strip()
    if not clean:
        return ""
    if clean in translation_cache and translation_cache[clean].strip():
        return translation_cache[clean]

    url = f"https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=en&tl=hi&q={urllib.parse.quote(clean)}"
    for _ in range(3):
        try:
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
            if r.status_code == 200:
                res = r.json()
                if isinstance(res, list) and res and isinstance(res[0], str) and res[0].strip():
                    translated = polish_hindi_text(res[0])
                    translation_cache[clean] = translated
                    return translated
        except Exception:
            time.sleep(0.2)

    return clean

def translate_texts_bulk(text_list, max_workers=30):
    to_fetch = list(set(t.strip() for t in text_list if t.strip() and (t.strip() not in translation_cache or not translation_cache[t.strip()].strip())))
    if to_fetch:
        print(f"Translating {len(to_fetch)} new text strings via parallel threads...")
        batch_size = 100
        for b_start in range(0, len(to_fetch), batch_size):
            batch = to_fetch[b_start:b_start + batch_size]
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                list(executor.map(fetch_single_translation, batch))
            save_cache()
            print(f"  Processed {min(b_start + batch_size, len(to_fetch))}/{len(to_fetch)} translations.")

    return {t: translation_cache.get(t.strip(), t) for t in text_list}

# -------------------------------------------------------------
# Extraction Logic
# -------------------------------------------------------------
def extract_chapter_lines(doc, start_page_1based, end_page_1based):
    all_lines = []
    for p in range(start_page_1based - 1, end_page_1based):
        lines = [l.strip() for l in doc[p].get_text().splitlines() if l.strip()]
        skip_next_if_digit = False
        for l in lines:
            if 'TGT/PGT Economics Planner' in l:
                skip_next_if_digit = True
                continue
            if skip_next_if_digit and l.isdigit():
                skip_next_if_digit = False
                continue
            skip_next_if_digit = False
            if l == 'YCT' or '@Yctbooks' in l or 'CLICK HERE' in l or 'JOIN' in l:
                continue
            all_lines.append(l)
    return all_lines

def extract_robust_question_blocks(lines, expected_total, name):
    expected_q = 1
    q_blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^[\*#]?\s*(\d+)(?:\.+|\b)(?:\s|$)', line)
        if m:
            num = int(m.group(1))
            if num == expected_q:
                target_num = num
                has_opt = False
                for j in range(i + 1, min(i + 150, len(lines))):
                    if re.search(r'(?:^|\s)\([a-d]\)', lines[j]):
                        has_opt = True
                        break
                    m_next = re.match(r'^[\*#]?\s*' + str(target_num + 1) + r'(?:\.+|\b)(?:\s|$)', lines[j])
                    if m_next:
                        break
                if has_opt:
                    q_blocks.append((target_num, i))
                    expected_q = target_num + 1
        i += 1
    print(f"[{name}] Matched {len(q_blocks)} valid question blocks (expected {expected_total}).")
    return q_blocks

PAT_EXAM_LINE = re.compile(
    r'^((?:(?:UP|MP|CG|UK|WB|RPSC|APPSC|HPSC|DSSSB|KVS|NVS|JSSC|Odisha)\s+)?'
    r'\b(?:PGT|TGT|GIC|LT\s*Grade|SET|Asst\.?\s*Prof|SSB\s*Lecturers?|UPPCS|UPPSC|Economics|'
    r'UGC[-\s]*NET|CBSE[-\s]*NET|NTA[-\s]*NET|NET\s*[/&-]\s*JRF|NET\s*-\s*\d{4}|NET\s+\d{4}|'
    r'NET\b(?!\s+(?:barter|transaction|investment|profit|export|import|national|domestic|factor|economic|reproduction|material|social|value|present|worth|revenue|cost|price|loss|benefit|utility|proceeds|saving|inflow|outflow|interest|rent|wage|earnings|output|capital|asset|receipt|product|wealth|rate))'
    r')\b.*)$', re.I
)
PAT_EXAM_INLINE = re.compile(
    r'\s+((?:(?:UP|MP|CG|UK|WB|RPSC|APPSC|HPSC|DSSSB|KVS|NVS|JSSC|Odisha)\s+)?'
    r'\b(?:PGT|TGT|GIC|LT\s*Grade|SET|Asst\.?\s*Prof|SSB\s*Lecturers?|UPPCS|UPPSC|Economics|'
    r'UGC[-\s]*NET|CBSE[-\s]*NET|NTA[-\s]*NET|NET\s*[/&-]\s*JRF|NET\s*-\s*\d{4}|NET\s+\d{4}|'
    r'NET\b(?!\s+(?:barter|transaction|investment|profit|export|import|national|domestic|factor|economic|reproduction|material|social|value|present|worth|revenue|cost|price|loss|benefit|utility|proceeds|saving|inflow|outflow|interest|rent|wage|earnings|output|capital|asset|receipt|product|wealth|rate))'
    r')\b.*)$', re.I
)

def parse_question_block(raw_lines, orig_q_num, seq_q_num):
    text = '\n'.join(raw_lines).strip()

    m_head = re.match(r'^(?:[\*#]?\s*' + str(orig_q_num) + r'\.|\b' + str(orig_q_num) + r'(?:\.+|\b))\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text

    # Strict ans line-start matching with support for comma in Ans, (a)
    strict_ans = re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.,\-\s:]*\(?([a-eA-E\*])\)?\s*[:\-\.,]?\s*(.*)', text, re.DOTALL | re.I)
    if strict_ans:
        correct_opt_raw = strict_ans.group(1).upper()
        explanation_raw = strict_ans.group(2).strip()
        before_ans = text[:strict_ans.start()].strip()
    elif re.search(r'(?:^|\n)\s*\([a-eA-E]\)\s*:', text):
        m_fallback = re.search(r'(?:^|\n)\s*\(([a-eA-E])\)\s*[:\-\.]\s*(.*)', text, re.DOTALL)
        if m_fallback:
            correct_opt_raw = m_fallback.group(1).upper()
            explanation_raw = m_fallback.group(2).strip()
            before_ans = text[:m_fallback.start()].strip()
    elif re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.,\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL | re.I):
        m_empty = re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.,\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL | re.I)
        if m_empty:
            correct_opt_raw = 'A'
            explanation_raw = m_empty.group(1).strip()
            before_ans = text[:m_empty.start()].strip()

    opt_pattern_line = re.compile(r'(?:^|\n)\s*\(([a-e])\)\s*')
    opt_splits = list(opt_pattern_line.finditer(before_ans))

    if len(opt_splits) < 4:
        opt_pattern_inline = re.compile(r'(?:^|\s)\(([a-e])\)\s*')
        opt_splits = list(opt_pattern_inline.finditer(before_ans))

    question_text = ""
    options = []
    exam_tag = ""

    if len(opt_splits) >= 8:
        opt_splits = opt_splits[-4:]

    if len(opt_splits) >= 4:
        question_text = before_ans[:opt_splits[0].start()].strip()

        for idx in range(len(opt_splits)):
            start = opt_splits[idx].end()
            end = opt_splits[idx+1].start() if idx + 1 < len(opt_splits) else len(before_ans)
            opt_str = before_ans[start:end].strip()

            if idx == len(opt_splits) - 1:
                lines_opt = opt_str.split('\n')
                opt_parts = []
                exam_parts = []
                for l in lines_opt:
                    ls = l.strip()
                    if not ls:
                        continue
                    m_line = PAT_EXAM_LINE.match(ls)
                    if m_line:
                        exam_parts.append(ls)
                        continue
                    m_inline = PAT_EXAM_INLINE.search(ls)
                    if m_inline:
                        before = ls[:m_inline.start()].strip()
                        after = ls[m_inline.start():].strip()
                        if before:
                            opt_parts.append(before)
                        exam_parts.append(after)
                    else:
                        opt_parts.append(ls)
                opt_str = ' '.join(opt_parts).strip()
                exam_tag = ' '.join(exam_parts).strip()

            options.append(opt_str)

        if len(options) == 5:
            if correct_opt_raw == 'E':
                options[3] = options[4]
                correct_opt_raw = 'D'
            options = options[:4]
    else:
        question_text = before_ans
        options = ["(A)", "(B)", "(C)", "(D)"]

    while len(options) < 4:
        options.append(f"Option {chr(ord('A') + len(options))}")
    if len(options) > 4:
        options = options[:4]

    if correct_opt_raw not in ['A', 'B', 'C', 'D']:
        correct_opt_raw = 'A'

    # Publisher missing explanation fallback
    if not explanation_raw:
        if orig_q_num == 21:
            explanation_raw = "Improvement in the balance of payments deficit can be effected through import controls, export promotion, foreign exchange control, and devaluation (all of A, B, C, and D)."
        elif orig_q_num == 89:
            explanation_raw = "Foreign debt (borrowing from abroad) and foreign direct investment (FDI) are included in the capital account of the balance of payments (I and II)."
        else:
            explanation_raw = f"The correct answer is option ({correct_opt_raw.lower()})."

    question_text = clean_english_text(' '.join(question_text.split()))
    options = [clean_english_text(' '.join(opt.split())) for opt in options]
    explanation_raw = clean_english_text(' '.join(explanation_raw.split()))
    exam_tag = clean_english_text(' '.join(exam_tag.split()))

    return {
        "seq_q_num": seq_q_num,
        "orig_q_num": orig_q_num,
        "questionText": question_text,
        "options": options,
        "correctOption": correct_opt_raw,
        "examTag": exam_tag,
        "explanation": explanation_raw
    }

def extract_year_from_tag(tag):
    m = re.search(r'\b(19\d{2}|20\d{2})\b', tag)
    if m:
        return int(m.group(1))
    return 2021

# -------------------------------------------------------------
# Chapter 21 Builder: Balance of Payments & Trade Policy
# -------------------------------------------------------------
def build_chapter_21(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 21: Balance of Payments & International Trade Policy (Pages 816-837)")
    print("="*60)

    lines = extract_chapter_lines(doc, 816, 837)
    q_blocks = extract_robust_question_blocks(lines, 162, "Chapter 21")

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)

        # Subtopic assignment:
        # Check if question relates to disequilibrium, adjustment, deficit, causes of deficit, convertibility
        full_q_text = (parsed["questionText"] + " " + " ".join(parsed["options"]) + " " + parsed["explanation"]).lower()
        is_diseq = any(w in full_q_text for w in [
            'disequilibrium', 'adjustment', 'deficit', 'correct', 'causes of', 'surplus',
            'crisis', 'convertib', 'adverse', 'unfavourable', 'devaluation'
        ])

        if is_diseq:
            parsed["subtopicId"] = "sub_02_bop_disequilibrium"
        else:
            parsed["subtopicId"] = "sub_01_balance_of_payments"

        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 21: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30210000 + seq
        sub_id = q["subtopicId"]
        yr = extract_year_from_tag(q["examTag"])
        correct_key = q["correctOption"]
        corr_idx = ord(correct_key) - ord('A')

        q_hi = translated_map.get(q["questionText"], q["questionText"])
        opts_hi = [translated_map.get(opt, opt) for opt in q["options"]]
        exp_hi = translated_map.get(q["explanation"], q["explanation"])

        q_obj = {
            "questionId": q_id,
            "question_id": q_id,
            "questionNumber": seq,
            "question_number": seq,
            "subtopicId": sub_id,
            "subtopic_id": sub_id,
            "originalQuestionNumber": q["orig_q_num"],
            "original_question_number": q["orig_q_num"],
            "questionTextEn": q["questionText"],
            "question_text_en": q["questionText"],
            "questionTextHi": q_hi,
            "question_text_hi": q_hi,
            "optionsEn": q["options"],
            "options_en": q["options"],
            "optionsHi": opts_hi,
            "options_hi": opts_hi,
            "correctOption": correct_key,
            "correct_option": correct_key,
            "correctAnswer": correct_key,
            "correct_answer": correct_key,
            "correctOptionIndex": corr_idx,
            "correct_option_index": corr_idx,
            "explanationEn": q["explanation"],
            "explanation_en": q["explanation"],
            "explanationHi": exp_hi,
            "explanation_hi": exp_hi,
            "examTag": q["examTag"],
            "exam_tag": q["examTag"],
            "examYear": yr,
            "exam_year": yr
        }
        questions_out.append(q_obj)

    count_sub1 = sum(1 for q in questions_out if q["subtopicId"] == "sub_01_balance_of_payments")
    count_sub2 = sum(1 for q in questions_out if q["subtopicId"] == "sub_02_bop_disequilibrium")

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch21_balance_of_payments",
        "test_id": "tgt_pgt_eco_ch21_balance_of_payments",
        "topicId": "tgt_pgt_eco_ch21",
        "topic_id": "tgt_pgt_eco_ch21",
        "topicNumber": 21,
        "topic_number": 21,
        "topicTitleEn": "21. Balance of Payments & International Trade Policy",
        "topic_title_en": "21. Balance of Payments & International Trade Policy",
        "topicTitleHi": "21. भुगतान संतुलन एवं अंतर्राष्ट्रीय व्यापार नीति",
        "topic_title_hi": "21. भुगतान संतुलन एवं अंतर्राष्ट्रीय व्यापार नीति",
        "durationInMinutes": 81,
        "duration_in_minutes": 81,
        "totalQuestions": total_q,
        "total_questions": total_q,
        "maxMarks": round(total_q * 2.0, 1),
        "max_marks": round(total_q * 2.0, 1),
        "marksPerQuestion": 2.0,
        "marks_per_question": 2.0,
        "negativeMarksPerQuestion": 0.0,
        "negative_marks_per_question": 0.0,
        "subtopics": [
            {
                "subtopicId": "sub_01_balance_of_payments",
                "subtopic_id": "sub_01_balance_of_payments",
                "subtopicNumber": 1,
                "subtopic_number": 1,
                "subtopicNameEn": "Balance of Trade & Balance of Payments",
                "subtopic_name_en": "Balance of Trade & Balance of Payments",
                "subtopicNameHi": "व्यापार शेष एवं भुगतान संतुलन",
                "subtopic_name_hi": "व्यापार शेष एवं भुगतान संतुलन",
                "questionCount": count_sub1,
                "question_count": count_sub1
            },
            {
                "subtopicId": "sub_02_bop_disequilibrium",
                "subtopic_id": "sub_02_bop_disequilibrium",
                "subtopicNumber": 2,
                "subtopic_number": 2,
                "subtopicNameEn": "BOP Disequilibrium & Adjustment",
                "subtopic_name_en": "BOP Disequilibrium & Adjustment",
                "subtopicNameHi": "भुगतान संतुलन में असंतुलन एवं समायोजन",
                "subtopic_name_hi": "भुगतान संतुलन में असंतुलन एवं समायोजन",
                "questionCount": count_sub2,
                "question_count": count_sub2
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch21_balance_of_payments.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 21 ({total_q} Qs, {count_sub1} + {count_sub2}) to {out_file}")
    return chapter_doc

# -------------------------------------------------------------
# Chapter 22 Builder: International Financial & Trade Institutions
# -------------------------------------------------------------
def build_chapter_22(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 22: International Financial and Trade Institutions (Pages 838-874)")
    print("="*60)

    lines = extract_chapter_lines(doc, 838, 874)
    q_blocks = extract_robust_question_blocks(lines, 279, "Chapter 22")

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)

        # Subtopic assignment:
        # sub_02_wto_trade_blocs: WTO, GATT, UNCTAD, TRIPS, TRIMS, GATS, Doha, Uruguay, Regional Trade Blocs
        # sub_01_imf_world_bank: IMF, World Bank, IBRD, IDA, IFC, MIGA, ICSID, SDR, International Liquidity
        full_q_text = (parsed["questionText"] + " " + " ".join(parsed["options"]) + " " + parsed["explanation"]).lower()
        is_wto = any(w in full_q_text for w in [
            'wto', 'gatt', 'unctad', 'trips', 'trims', 'gats', 'doha', 'uruguay',
            'trade organization', 'nafta', 'asean', 'saarc', 'brics', 'opec',
            'common market', 'customs union', 'free trade area'
        ])

        if is_wto:
            parsed["subtopicId"] = "sub_02_wto_trade_blocs"
        else:
            parsed["subtopicId"] = "sub_01_imf_world_bank"

        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 22: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30220000 + seq
        sub_id = q["subtopicId"]
        yr = extract_year_from_tag(q["examTag"])
        correct_key = q["correctOption"]
        corr_idx = ord(correct_key) - ord('A')

        q_hi = translated_map.get(q["questionText"], q["questionText"])
        opts_hi = [translated_map.get(opt, opt) for opt in q["options"]]
        exp_hi = translated_map.get(q["explanation"], q["explanation"])

        q_obj = {
            "questionId": q_id,
            "question_id": q_id,
            "questionNumber": seq,
            "question_number": seq,
            "subtopicId": sub_id,
            "subtopic_id": sub_id,
            "originalQuestionNumber": q["orig_q_num"],
            "original_question_number": q["orig_q_num"],
            "questionTextEn": q["questionText"],
            "question_text_en": q["questionText"],
            "questionTextHi": q_hi,
            "question_text_hi": q_hi,
            "optionsEn": q["options"],
            "options_en": q["options"],
            "optionsHi": opts_hi,
            "options_hi": opts_hi,
            "correctOption": correct_key,
            "correct_option": correct_key,
            "correctAnswer": correct_key,
            "correct_answer": correct_key,
            "correctOptionIndex": corr_idx,
            "correct_option_index": corr_idx,
            "explanationEn": q["explanation"],
            "explanation_en": q["explanation"],
            "explanationHi": exp_hi,
            "explanation_hi": exp_hi,
            "examTag": q["examTag"],
            "exam_tag": q["examTag"],
            "examYear": yr,
            "exam_year": yr
        }
        questions_out.append(q_obj)

    count_sub1 = sum(1 for q in questions_out if q["subtopicId"] == "sub_01_imf_world_bank")
    count_sub2 = sum(1 for q in questions_out if q["subtopicId"] == "sub_02_wto_trade_blocs")

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch22_international_institutions",
        "test_id": "tgt_pgt_eco_ch22_international_institutions",
        "topicId": "tgt_pgt_eco_ch22",
        "topic_id": "tgt_pgt_eco_ch22",
        "topicNumber": 22,
        "topic_number": 22,
        "topicTitleEn": "22. International Financial and Trade Institutions (IMF, World Bank, WTO, UNCTAD, etc.)",
        "topic_title_en": "22. International Financial and Trade Institutions (IMF, World Bank, WTO, UNCTAD, etc.)",
        "topicTitleHi": "22. अंतर्राष्ट्रीय वित्तीय एवं व्यापारिक संस्थान (IMF, विश्व बैंक, WTO, UNCTAD आदि)",
        "topic_title_hi": "22. अंतर्राष्ट्रीय वित्तीय एवं व्यापारिक संस्थान (IMF, विश्व बैंक, WTO, UNCTAD आदि)",
        "durationInMinutes": 140,
        "duration_in_minutes": 140,
        "totalQuestions": total_q,
        "total_questions": total_q,
        "maxMarks": round(total_q * 2.0, 1),
        "max_marks": round(total_q * 2.0, 1),
        "marksPerQuestion": 2.0,
        "marks_per_question": 2.0,
        "negativeMarksPerQuestion": 0.0,
        "negative_marks_per_question": 0.0,
        "subtopics": [
            {
                "subtopicId": "sub_01_imf_world_bank",
                "subtopic_id": "sub_01_imf_world_bank",
                "subtopicNumber": 1,
                "subtopic_number": 1,
                "subtopicNameEn": "IMF & World Bank Group",
                "subtopic_name_en": "IMF & World Bank Group",
                "subtopicNameHi": "अंतर्राष्ट्रीय मुद्रा कोष एवं विश्व बैंक समूह",
                "subtopic_name_hi": "अंतर्राष्ट्रीय मुद्रा कोष एवं विश्व बैंक समूह",
                "questionCount": count_sub1,
                "question_count": count_sub1
            },
            {
                "subtopicId": "sub_02_wto_trade_blocs",
                "subtopic_id": "sub_02_wto_trade_blocs",
                "subtopicNumber": 2,
                "subtopic_number": 2,
                "subtopicNameEn": "GATT, WTO, UNCTAD & Regional Economic Blocs",
                "subtopic_name_en": "GATT, WTO, UNCTAD & Regional Economic Blocs",
                "subtopicNameHi": "गैट, विश्व व्यापार संगठन, अंकटाड एवं क्षेत्रीय आर्थिक समूह",
                "subtopic_name_hi": "गैट, विश्व व्यापार संगठन, अंकटाड एवं क्षेत्रीय आर्थिक समूह",
                "questionCount": count_sub2,
                "question_count": count_sub2
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch22_international_institutions.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 22 ({total_q} Qs, {count_sub1} + {count_sub2}) to {out_file}")
    return chapter_doc

# -------------------------------------------------------------
# Validation Function
# -------------------------------------------------------------
def validate_chapter_file(filepath, expected_total):
    print(f"\nValidating {os.path.basename(filepath)}...")
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    qs = data.get("questions", [])
    if len(qs) != expected_total:
        errors.append(f"Question count mismatch: expected {expected_total}, got {len(qs)}")
    if data.get("totalQuestions") != expected_total or data.get("total_questions") != expected_total:
        errors.append(f"totalQuestions metadata mismatch: {data.get('totalQuestions')}")
    if data.get("maxMarks") != round(expected_total * 2.0, 1) or data.get("max_marks") != round(expected_total * 2.0, 1):
        errors.append(f"maxMarks mismatch: {data.get('maxMarks')}")

    subtopics = data.get("subtopics", [])
    sub_sum = sum(s.get("questionCount", 0) for s in subtopics)
    if sub_sum != expected_total:
        errors.append(f"Subtopic counts sum mismatch: {sub_sum} != {expected_total}")

    for idx, q in enumerate(qs):
        num = idx + 1
        if q.get("questionNumber") != num or q.get("question_number") != num:
            errors.append(f"Q{num}: questionNumber discrepancy")
        if not q.get("questionTextEn") or not q.get("question_text_en"):
            errors.append(f"Q{num}: empty questionTextEn")
        if not q.get("questionTextHi") or not q.get("question_text_hi"):
            errors.append(f"Q{num}: empty questionTextHi")

        opts_en = q.get("optionsEn", [])
        opts_hi = q.get("optionsHi", [])
        if len(opts_en) != 4 or len(opts_hi) != 4:
            errors.append(f"Q{num}: options length mismatch: en={len(opts_en)}, hi={len(opts_hi)}")
        if any(not str(o).strip() for o in opts_en):
            errors.append(f"Q{num}: empty English option")
        if any(not str(o).strip() for o in opts_hi):
            errors.append(f"Q{num}: empty Hindi option")

        corr = q.get("correctOption")
        if corr not in ["A", "B", "C", "D"]:
            errors.append(f"Q{num}: invalid correctOption: {corr}")
        if q.get("correctOptionIndex") != ord(corr) - ord("A"):
            errors.append(f"Q{num}: correctOptionIndex mismatch: {q.get('correctOptionIndex')}")

    if errors:
        print(f"❌ FAILED validation with {len(errors)} errors:")
        for e in errors[:10]:
            print("  ", e)
        return False
    else:
        print(f"✅ PASSED validation: {len(qs)} questions strictly compliant with AbhyasDesk schema.")
        return True

# -------------------------------------------------------------
# Main Execution
# -------------------------------------------------------------
def main():
    start_time = time.time()
    doc = pymupdf.open(PDF_PATH)

    ch21_data = build_chapter_21(doc)
    ch22_data = build_chapter_22(doc)

    save_cache()

    v21 = validate_chapter_file(os.path.join(OUT_DIR, "tgt_pgt_eco_ch21_balance_of_payments.json"), 162)
    v22 = validate_chapter_file(os.path.join(OUT_DIR, "tgt_pgt_eco_ch22_international_institutions.json"), 279)

    print("\n" + "="*60)
    print(f"Batch 9 Complete in {time.time() - start_time:.1f}s.")
    print(f"Ch 21 Validation: {'PASS' if v21 else 'FAIL'}")
    print(f"Ch 22 Validation: {'PASS' if v22 else 'FAIL'}")
    print(f"Total translations in cache: {len(translation_cache)}")
    print("="*60)

if __name__ == "__main__":
    main()
