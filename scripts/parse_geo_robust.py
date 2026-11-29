import pymupdf
import re
import os
import sys
import json

sys.path.insert(0, 'scripts')
from aps_decoder import decode_aps

PDF_PATH = r"C:\Users\yedde\Downloads\GEOGRAPHY CHAPTER-WISE SOLVED PAPERS.pdf"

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
    # Unicode split matras
    s = s.replace("ाे", "ो").replace("ाै", "ौ").replace("ाें", "ों").replace("ाैं", "ौं")
    # Geography specific APS fixes
    replacements = [
        ("भू-आक््रति", "भू-आकृति"), ("आक््रति", "आकृति"), ("क््रषि", "कृषि"), ("क््रत", "कृत"), ("क््रष्ण", "कृष्ण"),
        ("पेडrमेंट्", "पेडीमेंट"), ("पेडrमेंट", "पेडीमेंट"), ("शब्दवली", "शब्दावली"),
        ("उन्हेंने कह कि", "उन्होंने कहा कि"), ("उन्हेंने", "उन्होंने"),
        ("कह जाता है", "कहा जाता है"), ("कह गया", "कहा गया"), ("कह्ते हैं", "कहते हैं"),
        ("कह्ते", "कहते"), ("कह्ता", "कहता"), ("कह्ना", "कहना"),
        ("साथ हr", "साथ ही"), ("हr", "ही"), ("सहr", "सही"), ("नदr", "नदी"),
        ("तलछट्", "तलछट"), ("गिल्बर्ट्", "गिल्बर्ट"), ("डट्न", "डटन"),
        ("स्थल¤पाें", "स्थलरूपों"), ("स्थल¤प", "स्थलरूप"), ("¤प", "रूप"),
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
        ("fट्^वार्था", "ट्रिवार्था"), ("न्यूट्न", "न्यूटन"), ("£ेवेल", "ह्वेवेल"),
        ("जीवोम", "जीवोम"), ("बायोम", "बायोम"), ("इक्ता", "इक्ता"),
        ("पद्धfत", "पद्धति"), ("fनम्न", "निम्न"), ("fनम्नलिखित", "निम्नलिखित"),
        ("fकसी", "किसी"), ("fकस", "किस"), ("fकया", "किया"), ("fकए", "किए"),
        ("fदया", "दिया"), ("fदए", "दिए"), ("fदशा", "दिशा"), ("fबन्दु", "बिन्दु")
    ]
    for a, b in replacements:
        s = s.replace(a, b)
    # Strip unnecessary halants at word ends
    s = re.sub(r'([क-ह])्([\s\.,।\?!:;\)\]\"]|$)', r'\1\2', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def extract_subtopic_questions(doc, sp, ep, sub_id, sub_title_en, sub_title_hi):
    pages_text = []
    for p in range(sp - 1, min(ep, len(doc))):
        pages_text.append(clean_page(doc, p))
    full_text = '\n'.join(pages_text)

    ans_pattern = re.compile(r'(?:^|\n)\s*Ans\s*[\.:-]*\s*(?:\n\s*)?\(?([a-eA-E\*])\)?\s*[:\.-]?', re.MULTILINE)
    ans_matches = list(ans_pattern.finditer(full_text))

    questions = []
    exam_kw = [
        'PGT', 'TGT', 'GIC', 'GDC', 'LT', 'NET', 'JRF', 'SET', 'Asst', 'Prof',
        'Lect', 'UPPCS', 'PSC', 'KVS', 'NVS', 'DSSSB', 'RPSC', 'JSSC', 'UKPSC',
        'BPSC', 'HPSC', 'MPPSC', 'CGPSC', 'Exam', 'Shift', 'Paper', 'Grade', 'Pre'
    ]

    for i, m in enumerate(ans_matches):
        corr_opt = m.group(1).upper()
        if corr_opt == '*' or corr_opt not in ['A', 'B', 'C', 'D']:
            corr_opt = 'A'

        prev_boundary = ans_matches[i-1].end() if i > 0 else 0
        pre_text = full_text[prev_boundary:m.start()].strip()

        # Extract explanation of previous question
        q_num_matches = list(re.finditer(r'(?:^|\n)\s*(\d{1,4})\.\s+', pre_text))
        if not q_num_matches:
            continue

        # We need the true question boundary in pre_text
        # If there are numbered statements like 1. ..., 2. ..., find the highest numbered heading at beginning of a block
        first_q = q_num_matches[0]
        # But if pre_text starts with previous question's explanation, first_q might be in the explanation?
        # No, pre_text starts after previous question's Ans pattern!
        # The explanation of previous question ends where the next question number begins.
        # Let's find which match is the true question number:
        # In YCT, question numbers within a chapter are sequential 1, 2, 3...
        # So we can pick the match whose number is >= 1
        true_q_match = None
        if len(q_num_matches) == 1:
            true_q_match = q_num_matches[0]
        else:
            # If multiple, check if the first one is at or near the start after explanation
            # Usually previous explanation is at the top of pre_text, then "\n<N>. <Question>"
            # The true question number is usually the largest number or follows previous question number
            expected_num = len(questions) + 1
            for qm in q_num_matches:
                val = int(qm.group(1))
                if abs(val - expected_num) <= 3:
                    true_q_match = qm
                    break
            if not true_q_match:
                true_q_match = q_num_matches[0]

        if questions:
            raw_exp = pre_text[:true_q_match.start()].strip()
            # If this is the explanation for questions[-1]
            if raw_exp and not questions[-1].get('explanationHi'):
                dec_exp = clean_geo_hindi(decode_aps(raw_exp))
                questions[-1]['explanationHi'] = dec_exp
                questions[-1]['explanation'] = dec_exp

        # Current question and options
        q_and_opt = pre_text[true_q_match.start():].strip()
        q_num_val = int(true_q_match.group(1))

        # Separate question text and options
        opt_matches = list(re.finditer(r'(?:^|\s)(?:\(([a-dA-D])\)|([a-dA-D])\))\s*', q_and_opt))

        q_text_raw = ""
        opts_raw = []
        exam_tag = ""

        if len(opt_matches) >= 4:
            q_text_raw = q_and_opt[:opt_matches[0].start()].strip()
            # First 4 matches are A, B, C, D
            for idx_om in range(4):
                st = opt_matches[idx_om].end()
                en = opt_matches[idx_om+1].start() if idx_om + 1 < len(opt_matches) else len(q_and_opt)
                opts_raw.append(q_and_opt[st:en].strip())

            # Extract exam tag from option D
            last_opt = opts_raw[-1]
            last_lines = [l.strip() for l in last_opt.splitlines() if l.strip()]
            opt_d_lines = []
            tag_lines = []
            is_tag = True
            for l in reversed(last_lines):
                if is_tag and (any(kw in l for kw in exam_kw) or re.search(r'\b(19\d\d|20\d\d)\b', l)):
                    tag_lines.insert(0, l)
                else:
                    is_tag = False
                    opt_d_lines.insert(0, l)
            opts_raw[-1] = ' '.join(opt_d_lines).strip()
            exam_tag = ' | '.join(tag_lines).strip()
        else:
            # Try line based options or match question
            lines = [l.strip() for l in q_and_opt.splitlines() if l.strip()]
            q_lines = []
            for l in lines:
                if any(l.startswith(f"({x})") for x in ['a', 'b', 'c', 'd']):
                    opts_raw.append(l[3:].strip())
                elif not opts_raw:
                    q_lines.append(l)
            q_text_raw = ' '.join(q_lines)

        while len(opts_raw) < 4:
            opts_raw.append(f"Option {chr(65 + len(opts_raw))}")
        opts_raw = opts_raw[:4]

        # Clean Hindi for question and options
        q_text_clean = re.sub(r'^\d+\.\s*', '', q_text_raw).strip()
        q_hi = clean_geo_hindi(decode_aps(q_text_clean))
        opts_hi = [clean_geo_hindi(decode_aps(o)) for o in opts_raw]

        # Extract exam year
        yr_m = re.search(r'\b(19\d\d|20\d\d)\b', exam_tag)
        exam_yr = int(yr_m.group(1)) if yr_m else 2021

        questions.append({
            'bookQuestionNumber': q_num_val,
            'subtopicId': sub_id,
            'subtopicTitleEn': sub_title_en,
            'subtopicTitleHi': sub_title_hi,
            'questionTextHi': q_hi,
            'optionsHi': opts_hi,
            'correctOption': corr_opt,
            'examTag': exam_tag or f"TGT/PGT Geography PYQ",
            'examYear': exam_yr,
            'explanationHi': ""
        })

    # Last question explanation
    if questions and ans_matches:
        last_boundary = ans_matches[-1].end()
        last_exp = full_text[last_boundary:last_boundary+2000].strip()
        next_q_hdr = re.search(r'(?:^|\n)\s*\d{1,4}\.\s+', last_exp)
        if next_q_hdr:
            last_exp = last_exp[:next_q_hdr.start()]
        dec_exp = clean_geo_hindi(decode_aps(last_exp.strip()))
        questions[-1]['explanationHi'] = dec_exp

    return questions

doc = pymupdf.open(PDF_PATH)
qs_ch01 = extract_subtopic_questions(doc, 9, 14, "sub_01_meaning_scope",
                                     "(i) Definition, Nature, Dualism & Geographical Thought",
                                     "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन")

print(f"Extracted {len(qs_ch01)} questions from Chapter 1.")
for q in qs_ch01[:3]:
    print(f"\nQ#{q['bookQuestionNumber']} [{q['correctOption']}] ({q['examTag']}):")
    print("  Hi:", q['questionTextHi'][:100])
    print("  Opts:", q['optionsHi'])
    print("  Exp:", q['explanationHi'][:120])
