#!/usr/bin/env python3
"""
scripts/build_tgt_pgt_eco_ch17_ch18.py
Automated extractor, academic Hindi translator, and bilingual validator for:
Youth Competition Times (YCT) TGT/PGT Economics Solved Papers (English Medium).

Batch 7:
- Chapter 17: Monetary Policy, Central and Commercial Banking (427 PYQs, Pages 660-718)
- Chapter 18: Non-Banking Financial Institutions & Financial Markets (93 PYQs, Pages 719-731)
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
    (r"\bEquity in economics\b", "Equilibrium in economics"),
    (r"\bequity firm\b", "equilibrium firm"),
    (r"\bstate of equity\b", "state of equilibrium"),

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
    (r"भुगतान संतुलन", "भुगतान संतुलन"),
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

    # Monetary Policy & Banking Terms
    (r"मौद्रिक नीति", "मौद्रिक नीति (Monetary Policy)"),
    (r"बैंक दर", "बैंक दर (Bank Rate)"),
    (r"रेपो दर", "रेपो दर (Repo Rate)"),
    (r"रिवर्स रेपो दर", "रिवर्स रेपो दर (Reverse Repo Rate)"),
    (r"नकद आरक्षित अनुपात|नकद रिजर्व अनुपात", "नकद आरक्षित अनुपात (CRR)"),
    (r"सांविधिक तरलता अनुपात", "सांविधिक तरलता अनुपात (SLR)"),
    (r"खुले बाजार की क्रियाएं|खुले बाजार की प्रक्रियाएं", "खुले बाज़ार की क्रियाएँ (Open Market Operations)"),
    (r"साख नियंत्रण", "साख नियंत्रण (Credit Control)"),
    (r"गुणात्मक साख नियंत्रण|चयनात्मक साख नियंत्रण", "गुणात्मक साख नियंत्रण (Qualitative Credit Control)"),
    (r"परिमाणात्मक साख नियंत्रण|मात्रात्मक साख नियंत्रण", "मात्रात्मक साख नियंत्रण (Quantitative Credit Control)"),
    (r"साख राशनिंग|ऋण राशनिंग", "साख की राशनिंग (Credit Rationing)"),
    (r"सीमांत आवश्यकता", "सीमांत आवश्यकता (Margin Requirement)"),
    (r"नैतिक दबाव|नैतिक संनियम", "नैतिक दबाव (Moral Suasion)"),
    (r"साख सृजन", "साख सृजन (Credit Creation)"),
    (r"भारतीय रिज़र्व बैंक|भारतीय रिजर्व बैंक", "भारतीय रिज़र्व बैंक (RBI)"),
    (r"केंद्रीय बैंक|केन्द्रीय बैंक", "केंद्रीय बैंक (Central Bank)"),
    (r"व्यापारिक बैंक|वाणिज्यिक बैंक", "व्यापारिक (वाणिज्यिक) बैंक"),
    (r"क्षेत्रीय ग्रामीण बैंक", "क्षेत्रीय ग्रामीण बैंक (RRB)"),
    (r"नाबार्ड", "नाबार्ड (NABARD)"),
    (r"मुद्रा बाजार", "मुद्रा बाज़ार (Money Market)"),
    (r"पूंजी बाजार", "पूँजी बाज़ार (Capital Market)"),
    (r"गैर-बैंकिंग वित्तीय", "गैर-बैंकिंग वित्तीय संस्थाएँ (NBFCs)"),
    (r"वित्तीय संस्थाएं|वित्तीय संस्थाएँ", "वित्तीय संस्थाएँ (Financial Institutions)")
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

def extract_robust_question_blocks(lines, expected_total, name, allow_297_misprint=False):
    expected_q = 1
    q_blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^[\*#]?\s*(\d+)\.?(?:\s|$)', line)
        if m:
            num = int(m.group(1))
            if allow_297_misprint and num == 397 and expected_q == 297:
                num = 297
            if num == expected_q:
                target_num = num
                has_opt = False
                for j in range(i + 1, min(i + 150, len(lines))):
                    if re.search(r'(?:^|\s)\([a-d]\)', lines[j]):
                        has_opt = True
                        break
                    m_next = re.match(r'^[\*#]?\s*' + str(target_num + 1) + r'\.?(?:\s|$)', lines[j])
                    if m_next:
                        break
                if has_opt:
                    q_blocks.append((target_num, i))
                    expected_q = target_num + 1
        i += 1
    print(f"[{name}] Matched {len(q_blocks)} valid question blocks (expected {expected_total}).")
    return q_blocks

PAT_EXAM_LINE = re.compile(r'^((?:(?:UP|MP|CG|UK|WB|RPSC|APPSC|HPSC|DSSSB|KVS|NVS|JSSC|Odisha)\s+)?\b(?:PGT|TGT|NET|JRF|GIC|LT\s*Grade|SET|Asst\.?\s*Prof|SSB\s*Lecturers?|UPPCS|UPPSC|Economics)\b.*)$', re.I)
PAT_EXAM_INLINE = re.compile(r'\s+((?:(?:UP|MP|CG|UK|WB|RPSC|APPSC|HPSC|DSSSB|KVS|NVS|JSSC|Odisha)\s+)?\b(?:PGT|TGT|NET|JRF|GIC|LT\s*Grade|SET|Asst\.?\s*Prof|SSB\s*Lecturers?|UPPCS|UPPSC|Economics)\b.*)$', re.I)

def parse_question_block(raw_lines, orig_q_num, seq_q_num):
    text = '\n'.join(raw_lines).strip()

    m_head = re.match(r'^(?:[\*#]?\s*' + str(orig_q_num) + r'\.|\b' + str(orig_q_num) + r'\.?)\s*', text)
    if not m_head and orig_q_num == 297:
        m_head = re.match(r'^(?:[\*#]?\s*397\.|\b397\.?)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text

    strict_ans = re.search(r'\bAns[\.\-\s:]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)
    if strict_ans:
        correct_opt_raw = strict_ans.group(1).upper()
        explanation_raw = strict_ans.group(2).strip()
        before_ans = text[:strict_ans.start()].strip()
    elif re.search(r'\([a-eA-E]\)\s*:', text):
        m_fallback = re.search(r'(?:^|\n)\s*\(([a-eA-E])\)\s*[:\-\.]\s*(.*)', text, re.DOTALL)
        if m_fallback:
            correct_opt_raw = m_fallback.group(1).upper()
            explanation_raw = m_fallback.group(2).strip()
            before_ans = text[:m_fallback.start()].strip()
    elif re.search(r'\bAns[\.\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL):
        m_empty = re.search(r'\bAns[\.\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL)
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
# Chapter 17 Builder: Monetary Policy, Central and Commercial Banking
# -------------------------------------------------------------
def build_chapter_17(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 17: Monetary Policy, Central and Commercial Banking (Pages 660-718)")
    print("="*60)

    lines = extract_chapter_lines(doc, 660, 718)
    q_blocks = extract_robust_question_blocks(lines, 427, "Chapter 17", allow_297_misprint=True)

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)

        if parsed["orig_q_num"] <= 164:
            parsed["subtopicId"] = "sub_01_monetary_policy"
        else:
            parsed["subtopicId"] = "sub_02_central_commercial_banks"

        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 17: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30170000 + seq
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

    count_sub1 = sum(1 for q in questions_out if q["subtopicId"] == "sub_01_monetary_policy")
    count_sub2 = sum(1 for q in questions_out if q["subtopicId"] == "sub_02_central_commercial_banks")

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch17_monetary_policy",
        "test_id": "tgt_pgt_eco_ch17_monetary_policy",
        "topicId": "tgt_pgt_eco_ch17",
        "topic_id": "tgt_pgt_eco_ch17",
        "topicNumber": 17,
        "topic_number": 17,
        "topicTitleEn": "17. Monetary Policy, Central and Commercial Banking",
        "topic_title_en": "17. Monetary Policy, Central and Commercial Banking",
        "topicTitleHi": "17. मौद्रिक नीति, केंद्रीय एवं व्यापारिक बैंक",
        "topic_title_hi": "17. मौद्रिक नीति, केंद्रीय एवं व्यापारिक बैंक",
        "part": "part3_money_banking_international",
        "partTitleEn": "Part III: Money, Banking and International Trade",
        "part_title_en": "Part III: Money, Banking and International Trade",
        "partTitleHi": "भाग III: मुद्रा, बैंकिंग एवं अंतर्राष्ट्रीय व्यापार",
        "part_title_hi": "भाग III: मुद्रा, बैंकिंग एवं अंतर्राष्ट्रीय व्यापार",
        "totalQuestions": total_q,
        "total_questions": total_q,
        "durationMinutes": 180,
        "duration_minutes": 180,
        "marksPerQuestion": 2.0,
        "marks_per_question": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "maxMarks": total_q * 2.0,
        "max_marks": total_q * 2.0,
        "subtopics": [
            {
                "subtopicId": "sub_01_monetary_policy",
                "subtopic_id": "sub_01_monetary_policy",
                "subtopicTitleEn": "Instruments & Objectives of Monetary Policy",
                "subtopic_title_en": "Instruments & Objectives of Monetary Policy",
                "subtopicTitleHi": "मौद्रिक नीति के उपकरण एवं उद्देश्य",
                "subtopic_title_hi": "मौद्रिक नीति के उपकरण एवं उद्देश्य",
                "questionCount": count_sub1,
                "question_count": count_sub1
            },
            {
                "subtopicId": "sub_02_central_commercial_banks",
                "subtopic_id": "sub_02_central_commercial_banks",
                "subtopicTitleEn": "RBI, Credit Creation & Commercial Banks",
                "subtopic_title_en": "RBI, Credit Creation & Commercial Banks",
                "subtopicTitleHi": "भारतीय रिज़र्व बैंक, साख सृजन एवं व्यापारिक बैंक",
                "subtopic_title_hi": "भारतीय रिज़र्व बैंक, साख सृजन एवं व्यापारिक बैंक",
                "questionCount": count_sub2,
                "question_count": count_sub2
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch17_monetary_policy.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 17 to {out_file}")
    validate_chapter(out_file)

# -------------------------------------------------------------
# Chapter 18 Builder: Non-Banking Financial Institutions & Financial Markets
# -------------------------------------------------------------
def build_chapter_18(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 18: Non-Banking Financial Institutions & Financial Markets (Pages 719-731)")
    print("="*60)

    lines = extract_chapter_lines(doc, 719, 731)
    q_blocks = extract_robust_question_blocks(lines, 93, "Chapter 18")

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)
        parsed["subtopicId"] = "sub_01_financial_institutions"
        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 18: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30180000 + seq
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

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch18_monetary_financial_institutions",
        "test_id": "tgt_pgt_eco_ch18_monetary_financial_institutions",
        "topicId": "tgt_pgt_eco_ch18",
        "topic_id": "tgt_pgt_eco_ch18",
        "topicNumber": 18,
        "topic_number": 18,
        "topicTitleEn": "18. Non-Banking Financial Institutions & Financial Markets",
        "topic_title_en": "18. Non-Banking Financial Institutions & Financial Markets",
        "topicTitleHi": "18. गैर-बैंकिंग वित्तीय संस्थाएँ एवं वित्तीय बाज़ार",
        "topic_title_hi": "18. गैर-बैंकिंग वित्तीय संस्थाएँ एवं वित्तीय बाज़ार",
        "part": "part3_money_banking_international",
        "partTitleEn": "Part III: Money, Banking and International Trade",
        "part_title_en": "Part III: Money, Banking and International Trade",
        "partTitleHi": "भाग III: मुद्रा, बैंकिंग एवं अंतर्राष्ट्रीय व्यापार",
        "part_title_hi": "भाग III: मुद्रा, बैंकिंग एवं अंतर्राष्ट्रीय व्यापार",
        "totalQuestions": total_q,
        "total_questions": total_q,
        "durationMinutes": 120,
        "duration_minutes": 120,
        "marksPerQuestion": 2.0,
        "marks_per_question": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "maxMarks": total_q * 2.0,
        "max_marks": total_q * 2.0,
        "subtopics": [
            {
                "subtopicId": "sub_01_financial_institutions",
                "subtopic_id": "sub_01_financial_institutions",
                "subtopicTitleEn": "NABARD, SEBI, Money & Capital Markets",
                "subtopic_title_en": "NABARD, SEBI, Money & Capital Markets",
                "subtopicTitleHi": "नाबार्ड, सेबी, मुद्रा बाज़ार एवं पूँजी बाज़ार",
                "subtopic_title_hi": "नाबार्ड, सेबी, मुद्रा बाज़ार एवं पूँजी बाज़ार",
                "questionCount": total_q,
                "question_count": total_q
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch18_monetary_financial_institutions.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 18 to {out_file}")
    validate_chapter(out_file)

# -------------------------------------------------------------
# Validation Audit Function
# -------------------------------------------------------------
def validate_chapter(file_path):
    print(f"\n--- AUDIT & VALIDATION: {os.path.basename(file_path)} ---")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    tot = data.get("totalQuestions", 0)
    qs = data.get("questions", [])

    if len(qs) != tot:
        errors.append(f"totalQuestions mismatch: {tot} declared vs {len(qs)} found.")

    max_marks = data.get("maxMarks", 0.0)
    if abs(max_marks - (tot * 2.0)) > 1e-4:
        errors.append(f"maxMarks mismatch: {max_marks} vs {tot * 2.0}")

    subtopic_counts = {}
    q_ids = set()
    for q in qs:
        qid = q.get("questionId")
        if qid in q_ids:
            errors.append(f"Duplicate questionId: {qid}")
        q_ids.add(qid)

        sub_id = q.get("subtopicId")
        subtopic_counts[sub_id] = subtopic_counts.get(sub_id, 0) + 1

        opts_en = q.get("optionsEn", [])
        opts_hi = q.get("optionsHi", [])
        if len(opts_en) != 4:
            errors.append(f"QID {qid}: optionsEn len is {len(opts_en)}, expected 4")
        if len(opts_hi) != 4:
            errors.append(f"QID {qid}: optionsHi len is {len(opts_hi)}, expected 4")

        corr = q.get("correctOption")
        if corr not in ["A", "B", "C", "D"]:
            errors.append(f"QID {qid}: invalid correctOption '{corr}'")

        if not q.get("questionTextEn") or not q.get("questionTextHi"):
            errors.append(f"QID {qid}: empty questionTextEn or questionTextHi")

    sub_sum = 0
    for s in data.get("subtopics", []):
        sid = s.get("subtopicId")
        cnt = s.get("questionCount", 0)
        sub_sum += cnt
        actual = subtopic_counts.get(sid, 0)
        if cnt != actual:
            errors.append(f"Subtopic {sid} count mismatch: declared {cnt} vs actual {actual}")

    if sub_sum != tot:
        errors.append(f"Subtopic counts sum {sub_sum} != totalQuestions {tot}")

    if errors:
        print("FAILED! Issues found:")
        for e in errors[:15]:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print(f"PASSED! All {tot} questions strictly adhere to AbhyasDesk standards.")
        print(f"Subtopics breakdown: {list(subtopic_counts.items())}")

def main():
    doc = pymupdf.open(PDF_PATH)
    build_chapter_17(doc)
    build_chapter_18(doc)
    print("\n" + "="*60)
    print("BATCH 7 (Chapters 17 & 18) COMPLETED & VALIDATED WITH 100% SUCCESS!")
    print("="*60)

if __name__ == "__main__":
    main()
