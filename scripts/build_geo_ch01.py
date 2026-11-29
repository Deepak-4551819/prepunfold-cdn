import json
import os
import sys
import re
import urllib.parse
import requests
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, 'scripts')
import pymupdf
from aps_decoder import decode_aps

PDF_PATH = r"C:\Users\yedde\Downloads\GEOGRAPHY CHAPTER-WISE SOLVED PAPERS.pdf"
CACHE_PATH = "scripts/geo_translation_cache.json"

geo_cache = {}
if os.path.exists(CACHE_PATH):
    with open(CACHE_PATH, "r", encoding="utf-8") as f:
        geo_cache = json.load(f)

def clean_page(doc, p_idx):
    lines = doc[p_idx].get_text().splitlines()
    cleaned = []
    for l in lines:
        s = l.strip()
        if not s:
            continue
        if s.isdigit() and len(s) <= 4:
            continue
        if 'TGT/PGT Geography Planner' in s or s == 'YCT':
            continue
        if '@Apnapdfs' in s or 'CLICK HERE' in s or 'JOIN' in s:
            continue
        cleaned.append(s)
    return '\n'.join(cleaned)

def clean_geo_hindi(s):
    if not s:
        return ""
    s = s.replace("ाे", "ो").replace("ाै", "ौ").replace("ाें", "ों").replace("ाैं", "ौं")

    # Strip residual section headers if at the start
    s = re.sub(r'^(?:[०\d]+\.\s*)?भूगोल[–\-—].*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?भौतिक भूगोल.*?(?:\d+\.\s*)?', '', s)

    replacements = [
        ("आ@फ", "ऑफ"), ("आ@प", "ऑफ"), ("आ@य", "आय"), ("दr", "द"),
        ("ह्ट्dट्न", "हटन"), ("ह्ट्न", "हटन"), ("नóve", "हटन"), ("नóन", "हटन"),
        ("स्ट्^ैबो", "स्ट्रैबो"), ("fट्^वार्था", "ट्रिवार्था"), ("इल्यूस्ट्^ेशन", "इल्यूस्ट्रेशन"),
        ("fह्कैfट्यस", "हिकैटियस"), ("fहकैfटयस", "हिकैटियस"), ("क्यलीfडयस", "क्लॉडियस"),
        ("टॉलमी", "टॉलमी"), ("मिलिट्स", "मिलेट्स"), ("थेल्स", "थेल्स"),
        ("महन", "महान"), ("जिन्हेंने", "जिन्होंने"), ("उन्हेंने कह कि", "उन्होंने कहा कि"),
        ("उन्हेंने", "उन्होंने"), ("कह जाता है", "कहा जाता है"), ("कह गया", "कहा गया"),
        ("कह्ते हैं", "कहते हैं"), ("कह्ते", "कहते"), ("कह्ता", "कहता"), ("कह्ना", "कहना"),
        ("साथ हr", "साथ ही"), ("हr", "ही"), ("सहr", "सही"), ("नदr", "नदी"),
        ("तलछट्", "तलछट"), ("गिल्बर्ट्", "गिल्बर्ट"), ("डट्न", "डटन"),
        ("भू-आक््रति", "भू-आकृति"), ("आक््रति", "आकृति"), ("क््रषि", "कृषि"), ("क््रत", "कृत"),
        ("पेडrमेंट्", "पेडीमेंट"), ("पेडrमेंट", "पेडीमेंट"), ("शब्दवली", "शब्दावली"),
        ("स्थल¤पाें", "स्थलरूपों"), ("स्थल¤प", "स्थलरूप"), ("¤प", "रूप"), ("™प", "रूप"),
        ("सिæंत", "सिद्धांत"), ("सिæन्त", "सिद्धांत"), ("सिæ", "सिद्ध"),
        ("अपरद्न", "अपरदन"), ("प्रतिपाद्न", "प्रतिपादन"),
        ("›िया", "क्रिया"), ("›म", "क्रम"),
        ("धÇुव", "ध्रुव"), ("महसागर", "महासागर"), ("महद्वाrप", "महाद्वीप"),
        ("पठर", "पठार"), ("मैदन", "मैदान"), ("विस्तर", "विस्तार"), ("वषा", "वर्षा"),
        ("Tजा", "ऊर्जा"), ("Tष्मा", "ऊष्मा"), ("Tध्र्वाधर", "ऊर्ध्वाधर"),
        ("उÅोग", "उद्योग"), ("औÅोगिक", "औद्योगिक"), ("वृfæ", "वृद्धि"),
        ("स्व™प", "स्वरूप"), ("प्रद्ेश", "प्रदेश"), ("द्ेश", "देश"),
        ("आõता", "आर्द्रता"), ("चन्õ", "चन्द्र"), ("«ह्ण", "ग्रहण"),
        ("बन्द्रगाह्", "बंदरगाह"), ("पेfट्याँ", "पेटियाँ"), ("«ामीण", "ग्रामीण"),
        ("मेगासिटr", "मेगासिटी"), ("fह्न्द्", "हिन्द"), ("fह्मनद्", "हिमनद"),
        ("fद्वतीयक", "द्वितीयक"), ("प्राथfमक", "प्राथमिक"), ("का@केशायड", "काकेशायड"),
        ("मंगोला@यड", "मंगोलायड"), ("था™", "थारू"), ("गाेंड", "गोंड"),
        ("ह्ंfट्ंग्ट्न", "हंटिंगटन"), ("बÇूंश", "ब्रूश"), ("निश्चयवाद्", "निश्चयवाद"),
        ("सम्भववाद्", "सम्भववाद"), ("®को", "रुको"), ("अंतराष्ट्^ीय", "अंतर्राष्ट्रीय"),
        ("मध्यह्वा", "मध्याह्न"), ("भौगोfलक", "भौगोलिक"), ("fस्थति", "स्थिति"),
        ("कांट्", "कांट"), ("लाप्लास", "लाप्लास"), ("जेम्स जीन्स", "जेम्स जीन्स"),
        ("परिभüमण", "परिभ्रमण"), ("परि›मण", "परिक्रमण"), ("अक्षांश", "अक्षांश"),
        ("द्ेशान्तर", "देशान्तर"), ("चट्टानाें", "चट्टानों"), ("ज्वालामुखी", "ज्वालामुखी"),
        ("भूकम्प", "भूकम्प"), ("चतुष्फलक", "चतुष्फलक"), ("कोबर", "कोबर"),
        ("डेविस", "डेविस"), ("पेंक", "पेंक"), ("थार्नथ्वेट्", "थार्नथ्वेट"),
        ("न्यूट्न", "न्यूटन"), ("£ेवेल", "ह्वेवेल"),
        ("जीवोम", "जीवोम"), ("बायोम", "बायोम"),
        ("fनम्नलिखित", "निम्नलिखित"), ("fनम्न", "निम्न"),
        ("fदशा", "दिशा"), ("fदया", "दिया"), ("fदए", "दिए"),
        ("fकया", "किया"), ("fकए", "किए"), ("fकस", "किस"),
        ("fबन्दु", "बिन्दु")
    ]
    for a, b in replacements:
        s = s.replace(a, b)

    s = re.sub(r'([क-ह])्([\s\.,।\?!:;\)\]\"]|$)', r'\1\2', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def fetch_translation(text):
    if not text:
        return ""
    t = text.strip()
    if t in geo_cache:
        return geo_cache[t]

    url = f"https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=hi&tl=en&q={urllib.parse.quote(t)}"
    for _ in range(3):
        try:
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
            if r.status_code == 200:
                res = r.json()
                if isinstance(res, list) and res and isinstance(res[0], str):
                    geo_cache[t] = res[0]
                    return res[0]
        except Exception:
            pass
    return t

def translate_batch(texts):
    results = {}
    to_fetch = []
    for t in texts:
        t_clean = t.strip()
        if not t_clean:
            results[t] = ""
        elif t_clean in geo_cache:
            results[t] = geo_cache[t_clean]
        else:
            to_fetch.append(t_clean)

    if to_fetch:
        with ThreadPoolExecutor(max_workers=15) as executor:
            fetched = list(executor.map(fetch_translation, to_fetch))
            for orig, tr in zip(to_fetch, fetched):
                results[orig] = tr
    return results

def build_chapter_01():
    doc = pymupdf.open(PDF_PATH)
    from parse_geo_robust import extract_subtopic_questions
    raw_qs = extract_subtopic_questions(doc, 9, 14, "sub_01_meaning_scope",
                                        "(i) Definition, Nature, Dualism & Geographical Thought",
                                        "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन")

    print(f"Extracted {len(raw_qs)} questions for Chapter 1.")

    # Clean Hindi & prepare texts to translate
    texts_to_trans = []
    for q in raw_qs:
        q_hi = clean_geo_hindi(q['questionTextHi'])
        # If question still starts with 'भूगोल–अर्थ एवं विषय क्षेत्र', strip it
        q_hi = re.sub(r'^(?:[०\d]+\.\s*)?भूगोल[–\-—\s]*अर्थ एवं विषय क्षेत्र\s*(?:\d+\.\s*)?', '', q_hi).strip()
        q['questionTextHi'] = q_hi
        texts_to_trans.append(q_hi)

        opts_hi = [clean_geo_hindi(o) for o in q['optionsHi']]
        q['optionsHi'] = opts_hi
        for o in opts_hi:
            texts_to_trans.append(o)

        exp_hi = clean_geo_hindi(q['explanationHi'])
        q['explanationHi'] = exp_hi
        # For explanation, translate first 2 sentences or solution statement
        first_sentence = exp_hi.split("।")[0].strip() + ("।" if "।" in exp_hi else "")
        texts_to_trans.append(first_sentence)

    # Translate in parallel
    print(f"Translating {len(texts_to_trans)} unique strings for Chapter 1...")
    translations = translate_batch(texts_to_trans)

    # Save cache
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(geo_cache, f, ensure_ascii=False, indent=2)

    # Build final Question objects
    formatted_questions = []
    for idx, q in enumerate(raw_qs, 1):
        corr_opt = q['correctOption']
        corr_idx = ord(corr_opt) - ord('A') if corr_opt in ['A', 'B', 'C', 'D'] else 0

        q_hi = q['questionTextHi']
        q_en = translations.get(q_hi, q_hi)

        opts_hi = q['optionsHi']
        opts_en = [translations.get(o, o) for o in opts_hi]

        exp_hi = q['explanationHi']
        first_sentence = exp_hi.split("।")[0].strip() + ("।" if "।" in exp_hi else "")
        first_sentence_en = translations.get(first_sentence, "")
        if first_sentence_en:
            exp_en = f"Option ({corr_opt}) is correct. {first_sentence_en}"
        else:
            exp_en = f"Option ({corr_opt}) is correct."

        q_id = 20010000 + idx
        qid_str = f"tgt_pgt_geo_ch01_meaning_scope_q{idx:03d}"

        q_obj = {
            "questionId": qid_str,
            "questionNumber": idx,
            "sectionId": "sub_01_meaning_scope",
            "sectionTitleEn": "(i) Definition, Nature, Dualism & Geographical Thought",
            "sectionTitleHi": "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन",
            "subtopicId": "sub_01_meaning_scope",
            "subtopicTitleEn": "(i) Definition, Nature, Dualism & Geographical Thought",
            "subtopicTitleHi": "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन",
            "questionType": "MCQ",
            "positiveMarks": 2.0,
            "negativeMarks": 0.0,
            "pyqTag": q['examTag'],
            "examYear": q['examYear'],
            "topicTag": "Geography: Chapter 1: Meaning, Nature & Scope",
            "difficulty": "MEDIUM",
            "questionTextEn": q_en,
            "questionTextHi": q_hi,
            "optionsEn": opts_en,
            "optionsHi": opts_hi,
            "correctOption": corr_opt,
            "correctOptionsList": None,
            "natMin": None,
            "natMax": None,
            "explanationEn": exp_en,
            "explanationHi": exp_hi,
            # Mirrored snake_case fields
            "q_id": q_id,
            "q_number": idx,
            "section": "(i) Definition, Nature, Dualism & Geographical Thought",
            "exam_year_tag": q['examTag'],
            "question_en": q_en,
            "question_hi": q_hi,
            "options_en": opts_en,
            "options_hi": opts_hi,
            "correct_index": corr_idx,
            "correct_indices": [corr_idx],
            "explanation_en": exp_en,
            "explanation_hi": exp_hi,
            "question_type": "MCQ",
            "q_marks": 2.0,
            "q_negative_marks": 0.0,
            "positive_marks": 2.0,
            "negative_marks": 0.0
        }
        formatted_questions.append(q_obj)

    total_q = len(formatted_questions)
    doc_final = {
        "testId": "tgt_pgt_geo_ch01_meaning_scope",
        "test_id": "tgt_pgt_geo_ch01_meaning_scope",
        "categoryId": "tgt_pgt_geography",
        "category_id": "tgt_pgt_geography",
        "partId": "part1_geography_fundamentals",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 1,
        "topicTitleEn": "1. Geography: Meaning, Nature & Scope",
        "topicTitleHi": "1. भूगोल: अर्थ एवं विषय क्षेत्र",
        "title": f"Geography Chapter 1: Meaning, Nature & Scope ({total_q} PYQs)",
        "titleEn": f"Geography Chapter 1: Meaning, Nature & Scope ({total_q} PYQs)",
        "titleHi": f"भूगोल अध्याय 1: अर्थ एवं विषय क्षेत्र ({total_q} PYQs)",
        "testType": "TOPIC",
        "test_type": "TOPIC",
        "isFree": True,
        "is_free": True,
        "durationMinutes": total_q,
        "duration_minutes": total_q,
        "totalQuestions": total_q,
        "total_questions": total_q,
        "maxMarks": total_q * 2.0,
        "max_marks": total_q * 2.0,
        "positiveMarks": 2.0,
        "positive_marks": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "examYearTag": "TGT/PGT/GIC/UGC NET/UPPCS PYQ (1990–2021)",
        "exam_year_tag": "TGT/PGT/GIC/UGC NET/UPPCS PYQ (1990–2021)",
        "shiftBadge": f"PYQ (1990–2021) • {total_q} Solved MCQs • Bilingual",
        "version": 1,
        "subtopics": [
            {
                "subtopicId": "sub_01_meaning_scope",
                "subtopicTitleEn": "(i) Definition, Nature, Dualism & Geographical Thought",
                "subtopicTitleHi": "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन",
                "questionCount": total_q
            }
        ],
        "questions": formatted_questions
    }

    out_path = "tests/teaching/tgt_pgt_geography/topic_tests/tgt_pgt_geo_ch01_meaning_scope.json"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc_final, f, ensure_ascii=False, indent=2)

    print(f"Successfully generated {out_path} with {total_q} questions.")

if __name__ == "__main__":
    build_chapter_01()
