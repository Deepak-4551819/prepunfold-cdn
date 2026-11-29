#!/usr/bin/env python3
"""
scripts/build_tgt_pgt_eco_ch19_ch20.py
Automated extractor, academic Hindi translator, and bilingual validator for:
Youth Competition Times (YCT) TGT/PGT Economics Solved Papers (English Medium).

Batch 8:
- Chapter 19: Theory of International Trade & Terms of Trade (360 PYQs, Pages 732-786)
- Chapter 20: Foreign Exchange Rate & Devaluation (216 PYQs, Pages 787-815)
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

    # International Trade & Terms of Trade
    (r"\bHeckseher\b", "Heckscher"),
    (r"\bHeckscheer\b", "Heckscher"),
    (r"\bHaberler's\b", "Haberler's"),
    (r"\bLeontief paradox\b", "Leontief paradox"),
    (r"\bwiener\b", "Viner"),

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

    # International Trade Terminology
    (r"अंतर्राष्ट्रीय व्यापार|अंतरराष्ट्रीय व्यापार", "अंतर्राष्ट्रीय व्यापार (International Trade)"),
    (r"तुलनात्मक लागत सिद्धांत|तुलनात्मक लागत का सिद्धांत", "तुलनात्मक लागत सिद्धांत (Theory of Comparative Cost)"),
    (r"निरपेक्ष लाभ सिद्धांत|निरपेक्ष लागत सिद्धांत", "निरपेक्ष लाभ सिद्धांत (Absolute Advantage Theory)"),
    (r"अवसर लागत सिद्धांत", "अवसर लागत सिद्धांत (Opportunity Cost Theory)"),
    (r"हेक्शर-ओहलिन|हेक्शर - ओहलिन|हेकशेर-ओहलिन", "हेक्शर-ओहलिन सिद्धांत (Heckscher-Ohlin Theory)"),
    (r"लियोनटिफ विरोधाभास|लियोन्तीफ विरोधाभास", "लियोनटिफ विरोधाभास (Leontief Paradox)"),
    (r"साधन संपन्नता|साधन प्रचुरता", "साधन संपन्नता (Factor Endowments)"),
    (r"साधन मूल्य समानीकरण", "साधन मूल्य समानीकरण (Factor Price Equalization)"),
    (r"पारस्परिक मांग|पारस्परिक माँग", "पारस्परिक माँग (Reciprocal Demand)"),
    (r"ऑफर वक्र|प्रस्ताव वक्र", "प्रस्ताव वक्र (Offer Curve)"),
    (r"व्यापार की शर्तें|व्यापार की शर्ते", "व्यापार की शर्तें (Terms of Trade)"),
    (r"शुद्ध वस्तु-विनिमय व्यापार की शर्तें|कमोडिटी व्यापार की शर्तें", "शुद्ध वस्तु-विनिमय व्यापार की शर्तें (Net Barter / Commodity Terms of Trade)"),
    (r"सकल वस्तु-विनिमय व्यापार की शर्तें", "सकल वस्तु-विनिमय व्यापार की शर्तें (Gross Barter Terms of Trade)"),
    (r"आय व्यापार की शर्तें", "आय व्यापार की शर्तें (Income Terms of Trade)"),
    (r"एकल साधन व्यापार की शर्तें", "एकल साधन व्यापार की शर्तें (Single Factoral Terms of Trade)"),
    (r"द्वि-साधन व्यापार की शर्तें|द्विसाधन व्यापार की शर्तें", "द्वि-साधन व्यापार की शर्तें (Double Factoral Terms of Trade)"),
    (r"टैरिफ|प्रशुल्क|सीमा शुल्क", "प्रशुल्क (Tariff)"),
    (r"अनुकूलतम प्रशुल्क|इष्टतम प्रशुल्क", "अनुकूलतम प्रशुल्क (Optimum Tariff)"),
    (r"आयात कोटा", "आयात कोटा (Import Quota)"),
    (r"डंपिंग|राशिपातन", "राशिपातन (Dumping)"),
    (r"मुक्त व्यापार", "मुक्त व्यापार (Free Trade)"),
    (r"संरक्षण की नीति", "संरक्षण की नीति (Policy of Protection)"),
    (r"सीमा शुल्क संघ", "सीमा शुल्क संघ (Customs Union)"),
    (r"व्यापार सृजन प्रभाव|व्यापार सृजन", "व्यापार सृजन (Trade Creation)"),
    (r"व्यापार विचलन प्रभाव|व्यापार विचलन", "व्यापार विचलन (Trade Diversion)"),

    # Foreign Exchange Rate & Devaluation
    (r"विदेशी विनिमय दर", "विदेशी विनिमय दर (Foreign Exchange Rate)"),
    (r"स्थिर विनिमय दर", "स्थिर विनिमय दर (Fixed Exchange Rate)"),
    (r"परिवर्तनशील विनिमय दर|लचीली विनिमय दर|तैरती विनिमय दर", "लचीली (परिवर्तनशील) विनिमय दर (Floating Exchange Rate)"),
    (r"क्रय शक्ति समता सिद्धांत|क्रय-शक्ति समता सिद्धांत", "क्रय शक्ति समता सिद्धांत (Purchasing Power Parity Theory)"),
    (r"टकसाली समता सिद्धांत", "टकसाली समता सिद्धांत (Mint Parity Theory)"),
    (r"हाजिर बाजार|हाज़िर बाज़ार", "हाजिर बाज़ार (Spot Market)"),
    (r"वायदा बाजार|वायदा बाज़ार", "वायदा बाज़ार (Forward Market)"),
    (r"हेजिंग", "हेजिंग (जोखिम बचाव / Hedging)"),
    (r"अंतरपणन|आर्बिट्राज", "अंतरपणन (आर्बिट्राज / Arbitrage)"),
    (r"सट्टेबाजी", "सट्टेबाजी (Speculation)"),
    (r"अवमूल्यन", "अवमूल्यन (Devaluation)"),
    (r"अधिमूल्यन", "अधिमूल्यन (Overvaluation / Revaluation)"),
    (r"मूल्यह्रास", "मूल्यह्रास (Depreciation)"),
    (r"मार्शल-लर्नर शर्त|मार्शल लर्नर शर्त", "मार्शल-लर्नर शर्त (Marshall-Lerner Condition)"),
    (r"जे-वक्र प्रभाव|जे वक्र प्रभाव", "जे-वक्र प्रभाव (J-Curve Effect)")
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
        m = re.match(r'^[\*#]?\s*(\d+)\.+(?:\s|$)', line)
        if m:
            num = int(m.group(1))
            if num == expected_q:
                target_num = num
                has_opt = False
                for j in range(i + 1, min(i + 150, len(lines))):
                    if re.search(r'(?:^|\s)\([a-d]\)', lines[j]):
                        has_opt = True
                        break
                    m_next = re.match(r'^[\*#]?\s*' + str(target_num + 1) + r'\.+(?:\s|$)', lines[j])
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

    m_head = re.match(r'^(?:[\*#]?\s*' + str(orig_q_num) + r'\.|\b' + str(orig_q_num) + r'\.?)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text

    # Strict ans line-start matching to avoid "Both (a) and (b)"
    strict_ans = re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.\-\s:]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL | re.I)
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
    elif re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL | re.I):
        m_empty = re.search(r'(?:^|\n)\s*(?:Ans|And|Anx|Ams)[\.\-\s:]*\(\s*\)\s*:\s*(.*)', text, re.DOTALL | re.I)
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
# Chapter 19 Builder: Theory of International Trade & Terms of Trade
# -------------------------------------------------------------
def build_chapter_19(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 19: Theory of International Trade & Terms of Trade (Pages 732-786)")
    print("="*60)

    lines = extract_chapter_lines(doc, 732, 786)
    q_blocks = extract_robust_question_blocks(lines, 360, "Chapter 19")

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)

        # Subtopics boundary: 1..297 = sub_01_trade_theories, 298..360 = sub_02_terms_of_trade
        if parsed["orig_q_num"] <= 297:
            parsed["subtopicId"] = "sub_01_trade_theories"
        else:
            parsed["subtopicId"] = "sub_02_terms_of_trade"

        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 19: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30190000 + seq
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

    count_sub1 = sum(1 for q in questions_out if q["subtopicId"] == "sub_01_trade_theories")
    count_sub2 = sum(1 for q in questions_out if q["subtopicId"] == "sub_02_terms_of_trade")

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch19_international_trade_theories",
        "test_id": "tgt_pgt_eco_ch19_international_trade_theories",
        "topicId": "tgt_pgt_eco_ch19",
        "topic_id": "tgt_pgt_eco_ch19",
        "topicNumber": 19,
        "topic_number": 19,
        "topicTitleEn": "19. Theory of International Trade & Terms of Trade",
        "topic_title_en": "19. Theory of International Trade & Terms of Trade",
        "topicTitleHi": "19. अंतर्राष्ट्रीय व्यापार के सिद्धांत एवं व्यापार की शर्तें",
        "topic_title_hi": "19. अंतर्राष्ट्रीय व्यापार के सिद्धांत एवं व्यापार की शर्तें",
        "durationInMinutes": 180,
        "duration_in_minutes": 180,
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
                "subtopicId": "sub_01_trade_theories",
                "subtopic_id": "sub_01_trade_theories",
                "subtopicNumber": 1,
                "subtopic_number": 1,
                "subtopicNameEn": "Classical & Modern Trade Theories",
                "subtopic_name_en": "Classical & Modern Trade Theories",
                "subtopicNameHi": "प्रतिष्ठित एवं आधुनिक व्यापार सिद्धांत",
                "subtopic_name_hi": "प्रतिष्ठित एवं आधुनिक व्यापार सिद्धांत",
                "questionCount": count_sub1,
                "question_count": count_sub1
            },
            {
                "subtopicId": "sub_02_terms_of_trade",
                "subtopic_id": "sub_02_terms_of_trade",
                "subtopicNumber": 2,
                "subtopic_number": 2,
                "subtopicNameEn": "Terms of Trade, Tariffs & Protection",
                "subtopic_name_en": "Terms of Trade, Tariffs & Protection",
                "subtopicNameHi": "व्यापार की शर्तें, प्रशुल्क एवं संरक्षण",
                "subtopic_name_hi": "व्यापार की शर्तें, प्रशुल्क एवं संरक्षण",
                "questionCount": count_sub2,
                "question_count": count_sub2
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch19_international_trade_theories.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 19 ({total_q} Qs, {count_sub1} + {count_sub2}) to {out_file}")
    return chapter_doc

# -------------------------------------------------------------
# Chapter 20 Builder: Foreign Exchange Rate & Devaluation
# -------------------------------------------------------------
def build_chapter_20(doc):
    print("\n" + "="*60)
    print("EXTRACTING CHAPTER 20: Foreign Exchange Rate & Devaluation (Pages 787-815)")
    print("="*60)

    lines = extract_chapter_lines(doc, 787, 815)
    q_blocks = extract_robust_question_blocks(lines, 216, "Chapter 20")

    raw_questions = []
    for idx, (orig_num, line_idx) in enumerate(q_blocks):
        seq_num = idx + 1
        next_line_idx = q_blocks[idx + 1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        parsed = parse_question_block(raw_lines, orig_num, seq_num)

        # Subtopics boundary: 1..175 = sub_01_exchange_rate, 176..216 = sub_02_devaluation
        if parsed["orig_q_num"] <= 175:
            parsed["subtopicId"] = "sub_01_exchange_rate"
        else:
            parsed["subtopicId"] = "sub_02_devaluation"

        raw_questions.append(parsed)

    texts_to_translate = []
    for q in raw_questions:
        texts_to_translate.append(q["questionText"])
        for opt in q["options"]:
            texts_to_translate.append(opt)
        if q["explanation"]:
            texts_to_translate.append(q["explanation"])

    print(f"Total text segments for Chapter 20: {len(texts_to_translate)}")
    translated_map = translate_texts_bulk(texts_to_translate)

    questions_out = []
    for q in raw_questions:
        seq = q["seq_q_num"]
        q_id = 30200000 + seq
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

    count_sub1 = sum(1 for q in questions_out if q["subtopicId"] == "sub_01_exchange_rate")
    count_sub2 = sum(1 for q in questions_out if q["subtopicId"] == "sub_02_devaluation")

    total_q = len(questions_out)
    chapter_doc = {
        "testId": "tgt_pgt_eco_ch20_foreign_exchange_rate",
        "test_id": "tgt_pgt_eco_ch20_foreign_exchange_rate",
        "topicId": "tgt_pgt_eco_ch20",
        "topic_id": "tgt_pgt_eco_ch20",
        "topicNumber": 20,
        "topic_number": 20,
        "topicTitleEn": "20. Foreign Exchange Rate & Devaluation",
        "topic_title_en": "20. Foreign Exchange Rate & Devaluation",
        "topicTitleHi": "20. विदेशी विनिमय दर एवं अवमूल्यन",
        "topic_title_hi": "20. विदेशी विनिमय दर एवं अवमूल्यन",
        "durationInMinutes": 108,
        "duration_in_minutes": 108,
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
                "subtopicId": "sub_01_exchange_rate",
                "subtopic_id": "sub_01_exchange_rate",
                "subtopicNumber": 1,
                "subtopic_number": 1,
                "subtopicNameEn": "Theories of Foreign Exchange Rate",
                "subtopic_name_en": "Theories of Foreign Exchange Rate",
                "subtopicNameHi": "विदेशी विनिमय दर के सिद्धांत",
                "subtopic_name_hi": "विदेशी विनिमय दर के सिद्धांत",
                "questionCount": count_sub1,
                "question_count": count_sub1
            },
            {
                "subtopicId": "sub_02_devaluation",
                "subtopic_id": "sub_02_devaluation",
                "subtopicNumber": 2,
                "subtopic_number": 2,
                "subtopicNameEn": "Devaluation & Currency Elasticity",
                "subtopic_name_en": "Devaluation & Currency Elasticity",
                "subtopicNameHi": "अवमूल्यन एवं विदेशी मुद्रा लोच",
                "subtopic_name_hi": "अवमूल्यन एवं विदेशी मुद्रा लोच",
                "questionCount": count_sub2,
                "question_count": count_sub2
            }
        ],
        "questions": questions_out
    }

    out_file = os.path.join(OUT_DIR, "tgt_pgt_eco_ch20_foreign_exchange_rate.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chapter_doc, f, ensure_ascii=False, indent=2)
    print(f"Saved Chapter 20 ({total_q} Qs, {count_sub1} + {count_sub2}) to {out_file}")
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

    ch19_data = build_chapter_19(doc)
    ch20_data = build_chapter_20(doc)

    save_cache()

    v19 = validate_chapter_file(os.path.join(OUT_DIR, "tgt_pgt_eco_ch19_international_trade_theories.json"), 360)
    v20 = validate_chapter_file(os.path.join(OUT_DIR, "tgt_pgt_eco_ch20_foreign_exchange_rate.json"), 216)

    print("\n" + "="*60)
    print(f"Batch 8 Complete in {time.time() - start_time:.1f}s.")
    print(f"Ch 19 Validation: {'PASS' if v19 else 'FAIL'}")
    print(f"Ch 20 Validation: {'PASS' if v20 else 'FAIL'}")
    print(f"Total translations in cache: {len(translation_cache)}")
    print("="*60)

if __name__ == "__main__":
    main()
