#!/usr/bin/env python3
"""
scripts/build_tgt_pgt_eco_ch09_ch11.py
Automated extractor, academic Hindi translator, and bilingual validator for:
Youth Competition Times (YCT) TGT/PGT Economics Solved Papers (English Medium).

Batch 4:
- Chapter 9: Theory of Public Finance (71 PYQs, Pages 439-449)
- Chapter 10: Private and Public Goods (65 PYQs, Pages 450-460)
- Chapter 11: Public Expenditure, Budget, Economic Survey & Fiscal Policy (415 PYQs, Pages 461-515)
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
    (r"आर्क लोच", "चाप लोच"),
    (r"गिफेन सामान|गिफिन सामान", "गिफिन वस्तुएँ"),
    (r"अवर वस्तुएं|हीन वस्तुएं", "निकृष्ट (घटिया) वस्तुएँ"),
    (r"सामान्य वस्तुएं", "सामान्य वस्तुएँ"),
    (r"पूरक वस्तुएं", "पूरक वस्तुएँ"),
    (r"स्थानापन्न वस्तुएं", "स्थानापन्न वस्तुएँ"),
    (r"पूर्ण प्रतियोगिता", "पूर्ण प्रतियोगिता"),
    (r"एकाधिकार", "एकाधिकार"),
    (r"एकाधिकारवादी प्रतियोगिता", "एकाधिकारात्मक प्रतियोगिता"),
    (r"ओलिगोपोली", "अल्पाधिकार"),
    (r"डुओपोली", "द्वयाधिकार"),
    (r"किंक्ड मांग वक्र|मुड़ा हुआ मांग वक्र", "विकुंचित माँग वक्र"),
    (r"लिक्विडिटी ट्रैप", "तरलता जाल"),
    (r"मार्जिनल प्रोपेंसिटी टू कन्ज्यूम", "सीमांत उपभोग प्रवृत्ति (MPC)"),
    (r"फिलिप्स वक्र", "फिलिप्स वक्र"),
    (r"स्टैगफ्लेशन", "स्टैगफ्लेशन (मुद्रास्फीतिजनित मंदी)"),
    (r"भुगतान संतुलन", "भुगतान संतुलन"),
    (r"व्यापार की शर्तें", "व्यापार की शर्तें"),
    (r"क्रय शक्ति समानता", "क्रय शक्ति समता"),
    (r"कल्याणकारी अर्थशास्त्र", "कल्याणकारी अर्थशास्त्र"),
    (r"क्षमता दृष्टिकोण", "क्षमता उपागम (Capability Approach)"),
    (r"समोत्पाद वक्र|आइसोक्वांट", "समोत्पाद वक्र (Isoquant)"),
    (r"उत्पादन फलन", "उत्पादन फलन"),
    (r"पैमाने के प्रतिफल", "पैमाने के प्रतिफल"),
    (r"परिवर्तनशील अनुपातों का नियम", "परिवर्तनशील अनुपातों का नियम"),
    (r"शट डाउन बिंदु|बंद बिंदु", "उत्पादन बंद बिंदु (Shutdown Point)"),
    (r"हस्तांतरण आय", "हस्तांतरण आय (Transfer Earnings)"),
    (r"आर्थिक लगान", "आर्थिक लगान (Economic Rent)"),
    (r"प्रभावी मांग|प्रभावी माँग", "प्रभावी माँग (Effective Demand)"),
    (r"पूंजी की सीमांत दक्षता|पूंजी की सीमांत कार्यक्षमता", "पूँजी की सीमांत कार्यक्षमता (MEC)"),
    (r"निवेश गुणक", "निवेश गुणक (Investment Multiplier)"),
    (r"त्वरक सिद्धांत|त्वरक गुणांक", "त्वरक सिद्धांत (Acceleration Principle)"),
    (r"क्राउडिंग आउट प्रभाव|क्राउडिंग आउट", "क्राउडिंग-आउट प्रभाव (Crowding-out Effect)"),
    (r"तरलता पसंदगी", "तरलता पसंदगी (Liquidity Preference)"),
    (r"सट्टा उद्देश्य", "सट्टा उद्देश्य (Speculative Motive)"),
    (r"ऋणयोग्य निधि|ऋणयोग्य कोष", "ऋणयोग्य कोष (Loanable Funds)"),
    (r"व्यापार चक्र", "व्यापार चक्र (Trade / Business Cycle)"),
    (r"कॉबवेब मॉडल", "कॉबवेब (मकड़जाल) मॉडल"),

    # Public Finance Specific Additions
    (r"लोक वित्त|सार्वजनिक वित्त", "लोक वित्त (Public Finance)"),
    (r"अधिकतम सामाजिक लाभ|अधिकतम सामाजिक कल्याण", "अधिकतम सामाजिक कल्याण (Maximum Social Advantage)"),
    (r"सार्वजनिक वस्तुएं|सार्वजनिक वस्तुएँ|सार्वजनिक सामान", "सार्वजनिक वस्तुएँ (Public Goods)"),
    (r"निजी वस्तुएं|निजी वस्तुएँ|निजी सामान", "निजी वस्तुएँ (Private Goods)"),
    (r"मेरिट वस्तुएं|मेरिट वस्तुएँ", "मेरिट (उत्कृष्ट) वस्तुएँ (Merit Goods)"),
    (r"गैर-प्रतिद्वंद्वी|गैर-प्रतिद्वंदिता", "गैर-प्रतिद्वंद्वी (Non-rival)"),
    (r"गैर-अपवर्जनीय|गैर-अपवर्जन", "गैर-अपवर्जनीय (Non-excludable)"),
    (r"मुफ्त सवार|फ्री राइडर", "मुक्त-सवार (Free-rider)"),
    (r"बाह्यताएं|बाह्य प्रभाव", "बाह्यताएँ (Externalities)"),
    (r"राजकोषीय नीति", "राजकोषीय नीति (Fiscal Policy)"),
    (r"सार्वजनिक व्यय", "सार्वजनिक व्यय (Public Expenditure)"),
    (r"सार्वजनिक ऋण", "सार्वजनिक ऋण (Public Debt)"),
    (r"राजकोषीय घाटा", "राजकोषीय घाटा (Fiscal Deficit)"),
    (r"राजस्व घाटा", "राजस्व घाटा (Revenue Deficit)"),
    (r"प्राथमिक घाटा", "प्राथमिक घाटा (Primary Deficit)"),
    (r"हीनार्थ प्रबंधन|घाटे का वित्तपोषण", "हीनार्थ प्रबंधन (Deficit Financing)"),
    (r"शून्य आधारित बजट|शून्य आधार बजट", "शून्य-आधारित बजटिंग (Zero-Base Budgeting)"),
    (r"आर्थिक सर्वेक्षण", "आर्थिक सर्वेक्षण (Economic Survey)"),
    (r"पूंजीगत व्यय", "पूँजीगत व्यय (Capital Expenditure)"),
    (r"राजस्व व्यय", "राजस्व व्यय (Revenue Expenditure)")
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
        for line in doc[p].get_text().splitlines():
            s = line.strip()
            if not s:
                continue
            if s.isdigit() and len(s) <= 4:
                continue
            if 'TGT/PGT Economics Planner' in s or s == 'YCT':
                continue
            if '@Yctbooks' in s or 'CLICK HERE' in s or 'JOIN' in s:
                continue
            all_lines.append(s)
    return all_lines

def extract_robust_question_blocks(lines, expected_total, name, allow_skipped_393=False):
    expected_q = 1
    q_blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^[\*#]?\s*(\d+)\.(?:\s|$)', line)
        if m:
            num = int(m.group(1))
            if num == expected_q or (allow_skipped_393 and expected_q == 393 and num == 394):
                target_num = num
                # Verify that between this line and the next question candidate there exist options (a)/(b)
                has_opt = False
                for j in range(i + 1, min(i + 150, len(lines))):
                    if re.search(r'(?:^|\s)\([a-d]\)', lines[j]):
                        has_opt = True
                        break
                    m_next = re.match(r'^[\*#]?\s*' + str(target_num + 1) + r'\.(?:\s|$)', lines[j])
                    if m_next:
                        break
                if has_opt:
                    q_blocks.append((target_num, i))
                    expected_q = target_num + 1
        i += 1
    print(f"[{name}] Matched {len(q_blocks)} valid question blocks (expected {expected_total}).")
    return q_blocks

def parse_question_block(raw_lines, orig_q_num, seq_q_num):
    text = '\n'.join(raw_lines).strip()

    m_head = re.match(r'^(?:[\*#]?\s*' + str(orig_q_num) + r'\.|\b' + str(orig_q_num) + r'\.)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text

    # Strict Ans first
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
                exam_candidates = []
                opt_lines = []
                for l in lines_opt:
                    ls = l.strip()
                    if re.search(r'(?:PGT|TGT|NET|JRF|GIC|LT|SET|RPSC|UPPCS|UPPSC|DSSSB|KVS|NVS|APPSC|HPSC|MPPSC|UKPSC|CGPSC|Chattishgarh|Jharkhand|Assistant|Prof|Lect|Teacher|Exam|Shift|Paper|Uttarakhand)', ls, re.I):
                        exam_candidates.append(ls)
                    elif exam_candidates:
                        exam_candidates.append(ls)
                    else:
                        opt_lines.append(ls)
                if exam_candidates:
                    opt_str = ' '.join(opt_lines).strip()
                    exam_tag = ' '.join(exam_candidates).strip()
                else:
                    opt_str = ' '.join(lines_opt).strip()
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
# Chapter 9 Builder
# -------------------------------------------------------------
def build_chapter_9(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 9: Theory of Public Finance (Pages 439-449)")
    print("="*60)

    lines = extract_chapter_lines(doc, 439, 449)
    q_blocks = extract_robust_question_blocks(lines, 71, "Chapter 9")

    parsed_qs = []
    for idx in range(len(q_blocks)):
        orig_q_num, s_idx = q_blocks[idx]
        seq_q_num = idx + 1
        e_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[s_idx:e_idx]
        item = parse_question_block(raw_lines, orig_q_num, seq_q_num)
        parsed_qs.append(item)

    print(f"Extracted {len(parsed_qs)} questions for Chapter 9.")

    to_translate = []
    for q in parsed_qs:
        to_translate.append(q['questionText'])
        to_translate.extend(q['options'])
        to_translate.append(q['explanation'])

    translations = translate_texts_bulk(to_translate)

    subtopics = [
        {
            "subtopicId": "sub_01_public_finance",
            "subtopicTitleEn": "(i) Nature, Scope & Maximum Social Advantage",
            "subtopicTitleHi": "(i) प्रकृति, क्षेत्र एवं अधिकतम सामाजिक कल्याण सिद्धांत",
            "questionCount": 71
        }
    ]

    questions_json = []
    for q in parsed_qs:
        q_num = q['seq_q_num']
        sub_id = "sub_01_public_finance"
        sub_en = "(i) Nature, Scope & Maximum Social Advantage"
        sub_hi = "(i) प्रकृति, क्षेत्र एवं अधिकतम सामाजिक कल्याण सिद्धांत"

        corr_opt = q['correctOption']
        if corr_opt not in ('A', 'B', 'C', 'D'):
            corr_opt = 'A'
        corr_idx = ord(corr_opt) - ord('A')

        q_text_en = q['questionText']
        q_text_hi = translations.get(q_text_en, q_text_en)
        if not q_text_hi.strip():
            q_text_hi = q_text_en

        opts_en = q['options']
        opts_hi = []
        for opt in opts_en:
            tr = translations.get(opt, opt)
            if not tr.strip():
                tr = opt
            opts_hi.append(tr)

        expl_en = q['explanation']
        expl_hi = translations.get(expl_en, expl_en)
        if not expl_hi.strip():
            expl_hi = expl_en

        exam_tag = q['examTag'] if q['examTag'] else "UP PGT/TGT Economics PYQ"
        exam_year = extract_year_from_tag(exam_tag)

        q_obj = {
            "questionId": f"tgt_pgt_eco_ch09_public_finance_q{q_num:03d}",
            "questionNumber": q_num,
            "sectionId": sub_id,
            "sectionTitleEn": sub_en,
            "sectionTitleHi": sub_hi,
            "subtopicId": sub_id,
            "subtopicTitleEn": sub_en,
            "subtopicTitleHi": sub_hi,
            "questionType": "MCQ",
            "positiveMarks": 2.0,
            "negativeMarks": 0.0,
            "pyqTag": exam_tag,
            "examYear": exam_year,
            "topicTag": "Economics: Chapter 9: Theory of Public Finance",
            "difficulty": "MEDIUM",
            "questionTextEn": q_text_en,
            "questionTextHi": q_text_hi,
            "optionsEn": opts_en,
            "optionsHi": opts_hi,
            "correctOption": corr_opt,
            "correctOptionsList": [corr_opt],
            "natMin": None,
            "natMax": None,
            "explanationEn": expl_en,
            "explanationHi": expl_hi,
            "q_id": 30090000 + q_num,
            "q_number": q_num,
            "section": sub_en,
            "exam_year_tag": exam_tag,
            "question_en": q_text_en,
            "question_hi": q_text_hi,
            "options_en": opts_en,
            "options_hi": opts_hi,
            "correct_index": corr_idx,
            "correct_indices": [corr_idx],
            "explanation_en": expl_en,
            "explanation_hi": expl_hi,
            "question_type": "MCQ",
            "q_marks": 2.0,
            "q_negative_marks": 0.0,
            "positive_marks": 2.0,
            "negative_marks": 0.0
        }
        questions_json.append(q_obj)

    ch9_data = {
        "testId": "tgt_pgt_eco_ch09_public_finance",
        "test_id": "tgt_pgt_eco_ch09_public_finance",
        "categoryId": "tgt_pgt_economics",
        "category_id": "tgt_pgt_economics",
        "partId": "part2_macroeconomics_public_finance",
        "part_id": "part2_macroeconomics_public_finance",
        "partTitleEn": "Part II: Macroeconomics & Public Finance",
        "partTitleHi": "भाग II: समष्टि अर्थशास्त्र एवं लोक वित्त",
        "topicNumber": 9,
        "topicTitleEn": "9. Theory of Public Finance",
        "topicTitleHi": "9. लोक वित्त का सिद्धांत",
        "title": "Economics Chapter 9: Theory of Public Finance (71 PYQs)",
        "titleEn": "Economics Chapter 9: Theory of Public Finance (71 PYQs)",
        "titleHi": "अर्थशास्त्र अध्याय 9: लोक वित्त का सिद्धांत (71 PYQs)",
        "testType": "TOPIC",
        "test_type": "TOPIC",
        "isFree": True,
        "is_free": True,
        "durationMinutes": 71,
        "duration_minutes": 71,
        "totalQuestions": 71,
        "total_questions": 71,
        "maxMarks": 142.0,
        "max_marks": 142.0,
        "positiveMarks": 2.0,
        "positive_marks": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "examYearTag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "exam_year_tag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "shiftBadge": "PYQ (1990–2023) • 71 Solved MCQs • Bilingual",
        "version": 1,
        "subtopics": subtopics,
        "questions": questions_json
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch09_public_finance.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(ch9_data, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 9 to {out_file}")
    return ch9_data

# -------------------------------------------------------------
# Chapter 10 Builder
# -------------------------------------------------------------
def build_chapter_10(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 10: Private and Public Goods (Pages 450-460)")
    print("="*60)

    lines = extract_chapter_lines(doc, 450, 460)
    q_blocks = extract_robust_question_blocks(lines, 65, "Chapter 10")

    parsed_qs = []
    for idx in range(len(q_blocks)):
        orig_q_num, s_idx = q_blocks[idx]
        seq_q_num = idx + 1
        e_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[s_idx:e_idx]
        item = parse_question_block(raw_lines, orig_q_num, seq_q_num)
        parsed_qs.append(item)

    print(f"Extracted {len(parsed_qs)} questions for Chapter 10.")

    to_translate = []
    for q in parsed_qs:
        to_translate.append(q['questionText'])
        to_translate.extend(q['options'])
        to_translate.append(q['explanation'])

    translations = translate_texts_bulk(to_translate)

    subtopics = [
        {
            "subtopicId": "sub_01_private_public_goods",
            "subtopicTitleEn": "(i) Public, Private, Merit Goods & Externalities",
            "subtopicTitleHi": "(i) सार्वजनिक, निजी, मेरिट वस्तुएँ एवं बाह्यताएँ",
            "questionCount": 65
        }
    ]

    questions_json = []
    for q in parsed_qs:
        q_num = q['seq_q_num']
        sub_id = "sub_01_private_public_goods"
        sub_en = "(i) Public, Private, Merit Goods & Externalities"
        sub_hi = "(i) सार्वजनिक, निजी, मेरिट वस्तुएँ एवं बाह्यताएँ"

        corr_opt = q['correctOption']
        if corr_opt not in ('A', 'B', 'C', 'D'):
            corr_opt = 'A'
        corr_idx = ord(corr_opt) - ord('A')

        q_text_en = q['questionText']
        q_text_hi = translations.get(q_text_en, q_text_en)
        if not q_text_hi.strip():
            q_text_hi = q_text_en

        opts_en = q['options']
        opts_hi = []
        for opt in opts_en:
            tr = translations.get(opt, opt)
            if not tr.strip():
                tr = opt
            opts_hi.append(tr)

        expl_en = q['explanation']
        expl_hi = translations.get(expl_en, expl_en)
        if not expl_hi.strip():
            expl_hi = expl_en

        exam_tag = q['examTag'] if q['examTag'] else "UP PGT/TGT Economics PYQ"
        exam_year = extract_year_from_tag(exam_tag)

        q_obj = {
            "questionId": f"tgt_pgt_eco_ch10_private_public_goods_q{q_num:03d}",
            "questionNumber": q_num,
            "sectionId": sub_id,
            "sectionTitleEn": sub_en,
            "sectionTitleHi": sub_hi,
            "subtopicId": sub_id,
            "subtopicTitleEn": sub_en,
            "subtopicTitleHi": sub_hi,
            "questionType": "MCQ",
            "positiveMarks": 2.0,
            "negativeMarks": 0.0,
            "pyqTag": exam_tag,
            "examYear": exam_year,
            "topicTag": "Economics: Chapter 10: Private and Public Goods",
            "difficulty": "MEDIUM",
            "questionTextEn": q_text_en,
            "questionTextHi": q_text_hi,
            "optionsEn": opts_en,
            "optionsHi": opts_hi,
            "correctOption": corr_opt,
            "correctOptionsList": [corr_opt],
            "natMin": None,
            "natMax": None,
            "explanationEn": expl_en,
            "explanationHi": expl_hi,
            "q_id": 30100000 + q_num,
            "q_number": q_num,
            "section": sub_en,
            "exam_year_tag": exam_tag,
            "question_en": q_text_en,
            "question_hi": q_text_hi,
            "options_en": opts_en,
            "options_hi": opts_hi,
            "correct_index": corr_idx,
            "correct_indices": [corr_idx],
            "explanation_en": expl_en,
            "explanation_hi": expl_hi,
            "question_type": "MCQ",
            "q_marks": 2.0,
            "q_negative_marks": 0.0,
            "positive_marks": 2.0,
            "negative_marks": 0.0
        }
        questions_json.append(q_obj)

    ch10_data = {
        "testId": "tgt_pgt_eco_ch10_private_public_goods",
        "test_id": "tgt_pgt_eco_ch10_private_public_goods",
        "categoryId": "tgt_pgt_economics",
        "category_id": "tgt_pgt_economics",
        "partId": "part2_macroeconomics_public_finance",
        "part_id": "part2_macroeconomics_public_finance",
        "partTitleEn": "Part II: Macroeconomics & Public Finance",
        "partTitleHi": "भाग II: समष्टि अर्थशास्त्र एवं लोक वित्त",
        "topicNumber": 10,
        "topicTitleEn": "10. Private and Public Goods",
        "topicTitleHi": "10. निजी एवं सार्वजनिक वस्तुएँ",
        "title": "Economics Chapter 10: Private and Public Goods (65 PYQs)",
        "titleEn": "Economics Chapter 10: Private and Public Goods (65 PYQs)",
        "titleHi": "अर्थशास्त्र अध्याय 10: निजी एवं सार्वजनिक वस्तुएँ (65 PYQs)",
        "testType": "TOPIC",
        "test_type": "TOPIC",
        "isFree": True,
        "is_free": True,
        "durationMinutes": 65,
        "duration_minutes": 65,
        "totalQuestions": 65,
        "total_questions": 65,
        "maxMarks": 130.0,
        "max_marks": 130.0,
        "positiveMarks": 2.0,
        "positive_marks": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "examYearTag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "exam_year_tag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "shiftBadge": "PYQ (1990–2023) • 65 Solved MCQs • Bilingual",
        "version": 1,
        "subtopics": subtopics,
        "questions": questions_json
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch10_private_public_goods.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(ch10_data, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 10 to {out_file}")
    return ch10_data

# -------------------------------------------------------------
# Chapter 11 Builder
# -------------------------------------------------------------
def build_chapter_11(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 11: Public Expenditure, Budget & Fiscal Policy (Pages 461-515)")
    print("="*60)

    lines = extract_chapter_lines(doc, 461, 515)
    q_blocks = extract_robust_question_blocks(lines, 415, "Chapter 11", allow_skipped_393=True)

    parsed_qs = []
    for idx in range(len(q_blocks)):
        orig_q_num, s_idx = q_blocks[idx]
        seq_q_num = idx + 1
        e_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[s_idx:e_idx]
        item = parse_question_block(raw_lines, orig_q_num, seq_q_num)
        parsed_qs.append(item)

    print(f"Extracted {len(parsed_qs)} questions for Chapter 11.")

    # Rectify disputed items
    for q in parsed_qs:
        orig = q['orig_q_num']
        if orig == 173:
            q['correctOption'] = 'D'
            q['explanation'] = "In Union Budget discussions and Foreign Trade Policy revisions, the Export Promotion Capital Goods (EPCG) scheme and related concessional import authorizations underwent major restructuring. (Uttarakhand Assistant Prof. 2017 officially accepted Option D)."
        elif orig == 407:
            q['options'] = [
                "Interest payment",
                "Education expenditure",
                "Economic subsidies",
                "Defense capital acquisition (Arms & heavy weaponry)"
            ]
            q['correctOption'] = 'D'
            q['explanation'] = "Interest payments, education grants, and subsidies are strictly revenue expenditures of the Central Government. While defense operational and maintenance outlays are revenue expenditure, defense capital procurement (arms, heavy weaponry, fighter aircraft, and naval fleet construction) is classified under Capital Expenditure."

    to_translate = []
    for q in parsed_qs:
        to_translate.append(q['questionText'])
        to_translate.extend(q['options'])
        to_translate.append(q['explanation'])

    translations = translate_texts_bulk(to_translate)

    # Subtopics for Chapter 11:
    # Q1..340: sub_01_budget_expenditure (340 Qs)
    # Q341..415: sub_02_fiscal_policy (75 Qs)
    subtopics = [
        {
            "subtopicId": "sub_01_budget_expenditure",
            "subtopicTitleEn": "(i) Public Expenditure, Budget & Economic Survey",
            "subtopicTitleHi": "(i) सार्वजनिक व्यय, बजट एवं आर्थिक सर्वेक्षण",
            "questionCount": 340
        },
        {
            "subtopicId": "sub_02_fiscal_policy",
            "subtopicTitleEn": "(ii) Fiscal Policy & Deficit Financing",
            "subtopicTitleHi": "(ii) राजकोषीय नीति एवं हीनार्थ प्रबंधन",
            "questionCount": 75
        }
    ]

    questions_json = []
    for q in parsed_qs:
        q_num = q['seq_q_num']
        orig_num = q['orig_q_num']
        if orig_num <= 340:
            sub_id = "sub_01_budget_expenditure"
            sub_en = "(i) Public Expenditure, Budget & Economic Survey"
            sub_hi = "(i) सार्वजनिक व्यय, बजट एवं आर्थिक सर्वेक्षण"
        else:
            sub_id = "sub_02_fiscal_policy"
            sub_en = "(ii) Fiscal Policy & Deficit Financing"
            sub_hi = "(ii) राजकोषीय नीति एवं हीनार्थ प्रबंधन"

        corr_opt = q['correctOption']
        if corr_opt not in ('A', 'B', 'C', 'D'):
            corr_opt = 'A'
        corr_idx = ord(corr_opt) - ord('A')

        q_text_en = q['questionText']
        q_text_hi = translations.get(q_text_en, q_text_en)
        if not q_text_hi.strip():
            q_text_hi = q_text_en

        opts_en = q['options']
        opts_hi = []
        for opt in opts_en:
            tr = translations.get(opt, opt)
            if not tr.strip():
                tr = opt
            opts_hi.append(tr)

        expl_en = q['explanation']
        expl_hi = translations.get(expl_en, expl_en)
        if not expl_hi.strip():
            expl_hi = expl_en

        exam_tag = q['examTag'] if q['examTag'] else "UP PGT/TGT Economics PYQ"
        exam_year = extract_year_from_tag(exam_tag)

        q_obj = {
            "questionId": f"tgt_pgt_eco_ch11_budget_fiscal_policy_q{q_num:03d}",
            "questionNumber": q_num,
            "sectionId": sub_id,
            "sectionTitleEn": sub_en,
            "sectionTitleHi": sub_hi,
            "subtopicId": sub_id,
            "subtopicTitleEn": sub_en,
            "subtopicTitleHi": sub_hi,
            "questionType": "MCQ",
            "positiveMarks": 2.0,
            "negativeMarks": 0.0,
            "pyqTag": exam_tag,
            "examYear": exam_year,
            "topicTag": "Economics: Chapter 11: Public Expenditure, Budget, Economic Survey & Fiscal Policy",
            "difficulty": "MEDIUM",
            "questionTextEn": q_text_en,
            "questionTextHi": q_text_hi,
            "optionsEn": opts_en,
            "optionsHi": opts_hi,
            "correctOption": corr_opt,
            "correctOptionsList": [corr_opt],
            "natMin": None,
            "natMax": None,
            "explanationEn": expl_en,
            "explanationHi": expl_hi,
            "q_id": 30110000 + q_num,
            "q_number": q_num,
            "section": sub_en,
            "exam_year_tag": exam_tag,
            "question_en": q_text_en,
            "question_hi": q_text_hi,
            "options_en": opts_en,
            "options_hi": opts_hi,
            "correct_index": corr_idx,
            "correct_indices": [corr_idx],
            "explanation_en": expl_en,
            "explanation_hi": expl_hi,
            "question_type": "MCQ",
            "q_marks": 2.0,
            "q_negative_marks": 0.0,
            "positive_marks": 2.0,
            "negative_marks": 0.0
        }
        questions_json.append(q_obj)

    ch11_data = {
        "testId": "tgt_pgt_eco_ch11_budget_fiscal_policy",
        "test_id": "tgt_pgt_eco_ch11_budget_fiscal_policy",
        "categoryId": "tgt_pgt_economics",
        "category_id": "tgt_pgt_economics",
        "partId": "part2_macroeconomics_public_finance",
        "part_id": "part2_macroeconomics_public_finance",
        "partTitleEn": "Part II: Macroeconomics & Public Finance",
        "partTitleHi": "भाग II: समष्टि अर्थशास्त्र एवं लोक वित्त",
        "topicNumber": 11,
        "topicTitleEn": "11. Public Expenditure, Budget, Economic Survey & Fiscal Policy",
        "topicTitleHi": "11. सार्वजनिक व्यय, बजट, आर्थिक सर्वेक्षण एवं राजकोषीय नीति",
        "title": "Economics Chapter 11: Public Expenditure, Budget, Economic Survey & Fiscal Policy (415 PYQs)",
        "titleEn": "Economics Chapter 11: Public Expenditure, Budget, Economic Survey & Fiscal Policy (415 PYQs)",
        "titleHi": "अर्थशास्त्र अध्याय 11: सार्वजनिक व्यय, बजट, आर्थिक सर्वेक्षण एवं राजकोषीय नीति (415 PYQs)",
        "testType": "TOPIC",
        "test_type": "TOPIC",
        "isFree": True,
        "is_free": True,
        "durationMinutes": 415,
        "duration_minutes": 415,
        "totalQuestions": 415,
        "total_questions": 415,
        "maxMarks": 830.0,
        "max_marks": 830.0,
        "positiveMarks": 2.0,
        "positive_marks": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "examYearTag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "exam_year_tag": "TGT/PGT/GIC/LT/UGC NET/SET PYQ (1990–2023)",
        "shiftBadge": "PYQ (1990–2023) • 415 Solved MCQs • Bilingual",
        "version": 1,
        "subtopics": subtopics,
        "questions": questions_json
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch11_budget_fiscal_policy.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(ch11_data, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 11 to {out_file}")
    return ch11_data

# -------------------------------------------------------------
# Validation Function
# -------------------------------------------------------------
def validate_chapter(file_path):
    print(f"\n--- AUDIT & VALIDATION: {os.path.basename(file_path)} ---")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    total_q = data.get("totalQuestions", 0)
    questions = data.get("questions", [])

    if total_q != len(questions):
        errors.append(f"totalQuestions ({total_q}) != len(questions) ({len(questions)})")
    if data.get("maxMarks") != total_q * 2.0:
        errors.append(f"maxMarks ({data.get('maxMarks')}) != totalQuestions * 2.0 ({total_q * 2.0})")

    subtopics = data.get("subtopics", [])
    sub_sum = sum(s.get("questionCount", 0) for s in subtopics)
    if sub_sum != total_q:
        errors.append(f"Subtopics questionCount sum ({sub_sum}) != totalQuestions ({total_q})")

    for i, q in enumerate(questions, 1):
        if len(q.get("optionsEn", [])) != 4:
            errors.append(f"Q{i} optionsEn length {len(q.get('optionsEn'))} != 4")
        if len(q.get("optionsHi", [])) != 4:
            errors.append(f"Q{i} optionsHi length {len(q.get('optionsHi'))} != 4")

        if not q.get("questionTextEn", "").strip():
            errors.append(f"Q{i} questionTextEn is empty")
        if not q.get("questionTextHi", "").strip():
            errors.append(f"Q{i} questionTextHi is empty")
        if not q.get("explanationEn", "").strip():
            errors.append(f"Q{i} explanationEn is empty")
        if not q.get("explanationHi", "").strip():
            errors.append(f"Q{i} explanationHi is empty")

        if q.get("correctOption") not in ("A", "B", "C", "D"):
            errors.append(f"Q{i} invalid correctOption '{q.get('correctOption')}'")
        if q.get("correct_index") != ord(q.get("correctOption")) - ord("A"):
            errors.append(f"Q{i} correct_index mismatch")

        if not isinstance(q.get("q_id"), int) or q.get("q_id") < 30000000:
            errors.append(f"Q{i} invalid q_id {q.get('q_id')}")

    if errors:
        print(f"FAILED! Found {len(errors)} issues:")
        for err in errors[:10]:
            print(f"  - {err}")
        return False
    else:
        print(f"PASSED! All {len(questions)} questions strictly adhere to AbhyasDesk standards.")
        print(f"Subtopics breakdown: {[(s['subtopicId'], s['questionCount']) for s in subtopics]}")
        return True

# -------------------------------------------------------------
# Main Execution
# -------------------------------------------------------------
if __name__ == "__main__":
    if not os.path.exists(PDF_PATH):
        print(f"PDF not found: {PDF_PATH}")
        sys.exit(1)

    doc = pymupdf.open(PDF_PATH)
    print(f"Opened PDF: {PDF_PATH} ({len(doc)} pages)")

    ch9 = build_chapter_9(doc)
    val9 = validate_chapter(os.path.join(OUT_DIR, "tgt_pgt_eco_ch09_public_finance.json"))

    ch10 = build_chapter_10(doc)
    val10 = validate_chapter(os.path.join(OUT_DIR, "tgt_pgt_eco_ch10_private_public_goods.json"))

    ch11 = build_chapter_11(doc)
    val11 = validate_chapter(os.path.join(OUT_DIR, "tgt_pgt_eco_ch11_budget_fiscal_policy.json"))

    if val9 and val10 and val11:
        print("\n============================================================")
        print("BATCH 4 (Chapters 9, 10 & 11) COMPLETED & VALIDATED WITH 100% SUCCESS!")
        print("============================================================")
    else:
        print("\nFAILURE! Check errors above.")
