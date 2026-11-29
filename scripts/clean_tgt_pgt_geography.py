import json
import os
import glob
import re
import copy
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

GEO_DIR = "tests/teaching/tgt_pgt_geography"

# Non-printable control characters regex
CTRL_CHAR_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')

# KrutiDev / Chanakya Keystroke Map for Hindi Fields
KD_MAP = {
    'd': '्', 'D': '्', 'R': '।', 'k': 'ा', 'K': 'ा',
    's': 'े', 'S': 'े', 'w': 'ै', 'W': 'ॉ', 'q': 'ु',
    'a': 'ं', 'A': 'ा', 'V': 'न्', 'X': 'र्',
    'r': 'ी', 'h': 'ी', 'l': 'स', 'j': 'र', 'e': 'म',
    't': 'त', 'y': 'ल', 'u': 'न', 'i': 'प', 'o': 'व',
    'p': 'च', 'g': 'ह', 'c': 'ब', 'v': 'अ', 'b': 'इ',
    'n': 'द', 'm': 'उ', 'T': 'ऊ', 'I': 'घ', 'U': 'ध',
    'Y': 'थ', 'O': 'ष', 'P': 'प', 'F': 'ँ', 'B': 'ं',
    'E': 'िं', 'H': 'ह', 'N': 'न', 'M': 'श', 'Z': 'र्'
}

MIXED_WORD_RE = re.compile(r'[a-zA-Z]+[\u0900-\u097F]+|[\u0900-\u097F]+[a-zA-Z]+')

def clean_kd_word(w):
    if not w:
        return w
    m_lead = re.match(r'^([^\w\u0900-\u097F]+)', w)
    lead = m_lead.group(1) if m_lead else ''
    m_trail = re.search(r'([^\w\u0900-\u097F]+)$', w)
    trail = m_trail.group(1) if m_trail else ''

    core = w[len(lead):len(w)-len(trail)] if (lead or trail) else w
    if not MIXED_WORD_RE.search(core):
        return w
    if re.match(r'^(?:List-[A-Za-z0-9]+|NET-[A-Za-z0-9]+|Paper-[A-Za-z0-9]+|\([A-D]\)|[A-D]\b)$', core):
        return w

    core = core.replace('f]ज', 'जि').replace('f]म', 'मि').replace('f]', 'ि')
    res = []
    prev_char = ''
    for char in core:
        if char == 'C':
            res.append('ण' if prev_char in 'ष्म्यर' else 'ग')
            prev_char = 'ग'
        elif 'a' <= char <= 'z' or 'A' <= char <= 'Z':
            m = KD_MAP.get(char, '')
            res.append(m)
            prev_char = m[-1] if m else prev_char
        else:
            res.append(char)
            prev_char = char

    cleaned = ''.join(res)
    cleaned = cleaned.replace('ाे', 'ो').replace('ाी', 'ी').replace('ाै', 'ौ')
    cleaned = cleaned.replace('््', '्').replace('ाा', 'ा').replace('ीी', 'ी').replace('ेे', 'े')
    return lead + cleaned + trail

def clean_kd_line(text):
    if not text:
        return text
    parts = re.split(r'(\$[^\$]+\$)', text)
    cleaned_parts = []
    for part in parts:
        if part.startswith('$') and part.endswith('$'):
            cleaned_parts.append(part)
        else:
            words = part.split(' ')
            cleaned_words = [clean_kd_word(w) for w in words]
            cleaned_parts.append(' '.join(cleaned_words))
    return ''.join(cleaned_parts)

# High-frequency Geography literals & Chanakya / KrutiDev replacements
HINDI_LITERAL_REPLACEMENTS = [
    ('अøीका', 'अफ्रीका'),
    ('øंस', 'फ्रांस'),
    ('ø', 'फ्र'),
    ('केन्õ', 'केन्द्र'),
    ('समुõी', 'समुद्री'),
    ('समुõ', 'समुद्र'),
    ('õ', 'द्र'),
    ('पाf§मी', 'पश्चिमी'),
    ('पाf§म', 'पश्चिम'),
    ('f§', 'श्चि'),
    ('बÌड', 'बड़ा'),
    ('बÌडे', 'बड़े'),
    ('खाÌडr', 'खाड़ी'),
    (' खाÌडी ', ' खाड़ी '),
    (' खाÌडी', ' खाड़ी'),
    ('खाÌडी', 'खाड़ी'),
    ('Ìड', 'ड़'),
    ('बÇजील', 'ब्राजील'),
    ('आन्धÇ', 'आन्ध्र'),
    ('Ç', '्र'),
    ('गोलाæ', 'गोलार्ध'),
    ('विÅुत', 'विद्युत'),
    ('«ह', 'ग्रह'),
    ('Âf°', 'दृष्टि'),
    ('द्वाrप', 'द्वीप'),
    ('fद्ए', 'दिए'),
    ('िbद्', 'बिन्दु'),
    ('िbदु', 'बिंदु'),
    ('िb', 'िन्'),
    ('Âिष्ट', 'दृष्टि'),
    ('Âf', 'दृि'),
    ('Â', 'दृ'),
    ('eè', 'मों'),
    ('eे', 'मे'),
    ('eों', 'मों'),
    ('eq', 'मु'),
    ('eqं', 'मुं'),
    ('ceOÙe', 'मध्य'),
    ('Ûeej', 'चार'),
    ('Jem$e', 'वस्त्र'),
    ('ÛebnttodeW', 'चन्हूदड़ों'),
    ('Mióer', 'शिग्री'),
    ('miuee', 'उपला'),
    ('ÛeeJeu', 'चावल'),
    ('#es$e', 'क्षेत्र'),
    ('Ú$e', 'क्षेत्र'),
    ('Oece&', 'धर्म'),
    ('keâ', 'का'),
    ('mLe', 'स्थ'),
    ('mle', 'स्त'),
    ('kegâ', 'कु'),
    ('eqm', 'स्मि'),
    ('efm', 'स्मि'),
    ('cew$', 'मैत्र'),
    ('Õee', 'स्वा'),
    ('Õe', 'स्व'),
    ('Øee', 'प्रा'),
    ('Øe', 'प्र'),
    ('Deew', 'और'),
    ('Dees', 'ओ'),
    ('Dee', 'आ'),
    ('F&', 'ई'),
    ('Gâ', 'ऊ'),
    ('Sâ', 'ऐ'),
    ('Heâ', 'फ'),
    ('òe', 'त्त'),
    ('Ée', 'द्व'),
    ('Üe', 'द्व'),
    ('Íe', 'छ'),
    ('Îe', 'द्र'),
    ('Ïe', 'द्ध'),
    ('óe', 'ट्ट'),
    ('vOe', 'न्ध'),
    ('vOeer', 'न्धी'),
    ('vOee', 'न्धा'),
    ('(ँ)', '(B)'),
    ('विकल्प (ँ)', 'विकल्प (B)'),
    ('विकल्प ँ', 'विकल्प B'),
    ('option (ँ)', 'option (B)'),
    ('option ँ', 'option B'),
]

def clean_roman_numerals(s):
    if not s or not isinstance(s, str):
        return s
    s = re.sub(r'List\s*-\s*घघ', 'List - II', s)
    s = re.sub(r'List-घघ', 'List-II', s)
    s = re.sub(r'List\s*-\s*घ\b', 'List - I', s)
    s = re.sub(r'List-घ\b', 'List-I', s)
    s = re.sub(r'List\s*-\s*घघ्घ', 'List - III', s)
    s = re.sub(r'List-घघ्घ', 'List-III', s)
    s = re.sub(r'List\s*-\s*घV', 'List - IV', s)
    s = re.sub(r'List-घV', 'List-IV', s)
    s = re.sub(r'घ\s+and\s+घघ', 'I and II', s)
    s = re.sub(r'घ\s+तथा\s+घघ', 'I तथा II', s)
    s = re.sub(r'घ\s+एवं\s+घघ', 'I एवं II', s)
    s = re.sub(r'\(घghgh\)', '(III)', s)
    s = re.sub(r'\(घघ्घ\)', '(III)', s)
    s = re.sub(r'\(घघ\)', '(II)', s)
    s = re.sub(r'\(घ\)', '(I)', s)
    s = re.sub(r'\(dhgh\)', '(II)', s)
    s = re.sub(r'\bghgh\b', 'III', s)
    s = re.sub(r'\bdhgh\b', 'II', s)
    s = re.sub(r'\bGhaV\b', 'IV', s)
    s = re.sub(r'Act xxxd op', 'Act XXI of', s)
    s = re.sub(r'Act xxiii op', 'Act XXIII of', s)
    s = re.sub(r'Act XXdhV op', 'Act XXV of', s)
    s = re.sub(r'सूची-I्', 'सूची-I', s)
    s = re.sub(r'सूची-II्', 'सूची-II', s)
    s = re.sub(r'सूची-III्', 'सूची-III', s)
    s = re.sub(r'सूची-IV्', 'सूची-IV', s)
    s = re.sub(r'List-I्', 'List-I', s)
    s = re.sub(r'List-II्', 'List-II', s)
    s = re.sub(r'List-III्', 'List-III', s)
    s = re.sub(r'List-IV्', 'List-IV', s)
    s = re.sub(r'II्', 'II', s)
    s = re.sub(r'I्', 'I', s)
    return s

def clean_unbalanced_dollars_in_str(s):
    if not s or '$' not in s:
        return s
    # Count occurrences of $
    cnt = s.count('$')
    if cnt % 2 != 0:
        # If odd number of $, strip dangling single $ or balance it
        if s.endswith('$'):
            s = s[:-1]
        elif s.startswith('$'):
            s = s[1:]
        else:
            # Replace unpaired $ with empty string
            s = re.sub(r'(?<!\$)\$([^\$]*)$', r'\1', s)
    return s

def clean_hindi_text(text):
    if not text or not isinstance(text, str):
        return text

    # 1. Strip non-printable ASCII control characters
    s = CTRL_CHAR_RE.sub('', text)

    # 2. Corrupted Roman numerals
    s = clean_roman_numerals(s)

    # 3. Unbalanced dollars
    s = clean_unbalanced_dollars_in_str(s)

    # 4. Replace specific literal artifacts
    for k, v in HINDI_LITERAL_REPLACEMENTS:
        if k in s:
            s = s.replace(k, v)

    # 5. Apply KrutiDev regexes for Devanagari ligatures
    s = re.sub(r'q([\u0915-\u0939](?:्[\u0915-\u0939])*)', r'\1ि', s)
    s = re.sub(r'f([\u0915-\u0939]्[\u0915-\u0939])', r'\1ि', s)
    s = re.sub(r'f([\u0915-\u0939])', r'\1ि', s)

    s = re.sub(r'(\d+)वाR\b', r'\1वाँ', s)
    s = re.sub(r'([\u0900-\u097F]+वा)R\b', r'\1ँ', s)
    s = re.sub(r'\bवाR\b', 'वाँ', s)
    s = re.sub(r'\bथाR\b', 'था।', s)

    s = re.sub(r'([\u0915-\u0939])ाa\b', r'र्\1ी', s)
    s = re.sub(r'([\u0915-\u0939]्?[\u0915-\u0939])ा?r\b', r'\1ी', s)
    s = re.sub(r'([\u0915-\u0939]+)d([\u0915-\u0939]+)', r'\1्\2', s)

    # 6. Apply clean_kd_line for any remaining Chanakya/KrutiDev words
    s = clean_kd_line(s)

    return s

# Common English OCR / Devanagari translation dictionaries for Geography options & text
ENGLISH_GEO_TRANSLATIONS = {
    'उत्तर प्रदेश': 'Uttar Pradesh',
    'मध्य प्रदेश': 'Madhya Pradesh',
    'हिमाचल प्रदेश': 'Himachal Pradesh',
    'आंध्र प्रदेश': 'Andhra Pradesh',
    'अरुणाचल प्रदेश': 'Arunachal Pradesh',
    'पश्चिम बंगाल': 'West Bengal',
    'तमिलनाडु': 'Tamil Nadu',
    'महाराष्ट्र': 'Maharashtra',
    'राजस्थान': 'Rajasthan',
    'गुजरात': 'Gujarat',
    'कर्नाटक': 'Karnataka',
    'केरल': 'Kerala',
    'ओडिशा': 'Odisha',
    'पंजाब': 'Punjab',
    'हरियाणा': 'Haryana',
    'बिहार': 'Bihar',
    'झारखंड': 'Jharkhand',
    'छत्तीसगढ़': 'Chhattisgarh',
    'उत्तराखंड': 'Uttarakhand',
    'असम': 'Assam',
    'मेघालय': 'Meghalaya',
    'त्रिपुरा': 'Tripura',
    'मिजोरम': 'Mizoram',
    'मणिपुर': 'Manipur',
    'नागालैंड': 'Nagaland',
    'सिक्किम': 'Sikkim',
    'गोवा': 'Goa',
    'भारत': 'India',
    'हिमालय': 'Himalayas',
    'गंगा': 'Ganga',
    'यमुना': 'Yamuna',
    'ब्रह्मपुत्र': 'Brahmaputra',
    'नर्मदा': 'Narmada',
    'ताप्ती': 'Tapti',
    'गोदावरी': 'Godavari',
    'कृष्णा': 'Krishna',
    'कावेरी': 'Kaveri',
    'कर्क रेखा': 'Tropic of Cancer',
    'मकर रेखा': 'Tropic of Capricorn',
    'विषुवत रेखा': 'Equator',
    'भूमध्य रेखा': 'Equator',
    'एशिया': 'Asia',
    'अफ्रीका': 'Africa',
    'यूरोप': 'Europe',
    'उत्तरी अमेरिका': 'North America',
    'दक्षिणी अमेरिका': 'South America',
    'ऑस्ट्रेलिया': 'Australia',
    'अंटार्कटिका': 'Antarctica',
    'प्रशांत महासागर': 'Pacific Ocean',
    'अटलांटिक महासागर': 'Atlantic Ocean',
    'हिंद महासागर': 'Indian Ocean',
    'आर्कटिक महासागर': 'Arctic Ocean',
    'दक्षिण चीन सागर': 'South China Sea',
    'अरब सागर': 'Arabian Sea',
    'बंगाल की खाड़ी': 'Bay of Bengal',
    'लाल सागर': 'Red Sea',
    'काला सागर': 'Black Sea',
    'कैस्पियन सागर': 'Caspian Sea',
    'भूमध्य सागर': 'Mediterranean Sea',
    'केवल 1': 'Only 1',
    'केवल 2': 'Only 2',
    'केवल 3': 'Only 3',
    '1 और 2': '1 and 2',
    '2 और 3': '2 and 3',
    '1 और 3': '1 and 3',
    '1, 2 और 3': '1, 2 and 3',
    'सभी': 'All of the above',
    'इनमें से कोई नहीं': 'None of the above',
    'इनमे से कोई नहीं': 'None of the above',
    'उपर्युक्त सभी': 'All of the above',
}

def clean_english_text(text):
    if not text or not isinstance(text, str):
        return text

    # 1. Strip non-printable ASCII control characters
    s = CTRL_CHAR_RE.sub('', text)

    # 2. Corrupted Roman numerals
    s = clean_roman_numerals(s)

    # 3. Unbalanced dollars
    s = clean_unbalanced_dollars_in_str(s)

    # 4. Standard HTML entity & OCR fixes
    s = s.replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    s = s.replace('aâ€™', "'").replace('aâ€“', "–").replace('aâ€—', "—")
    s = s.replace('â€"', '"').replace('â€\'', "'")

    # 5. Fix (ँ) in English
    s = s.replace('(ँ)', '(B)').replace('option (ँ)', 'option (B)').replace('option ँ', 'option B')

    # 6. Translate Devanagari words in English fields if present
    for k, v in ENGLISH_GEO_TRANSLATIONS.items():
        if k in s:
            s = s.replace(k, v)

    # If Devanagari characters still remain, replace known patterns
    if DEVANAGARI_RE.search(s):
        # Remove standalone option prefixes like (a) या (A) or Devanagari option prefixes
        s = re.sub(r'^\([a-zA-D]\)\s*[\u0900-\u097F]+', '', s).strip() or s

    return s

def sync_question_keys(q):
    # Ensure all camelCase and snake_case mirror keys match
    q['questionTextEn'] = clean_english_text(q.get('questionTextEn', ''))
    q['question_en'] = q['questionTextEn']

    q['questionTextHi'] = clean_hindi_text(q.get('questionTextHi', ''))
    q['question_hi'] = q['questionTextHi']

    q['explanationEn'] = clean_english_text(q.get('explanationEn', ''))
    q['explanation_en'] = q['explanationEn']

    q['explanationHi'] = clean_hindi_text(q.get('explanationHi', ''))
    q['explanation_hi'] = q['explanationHi']

    opts_en = [clean_english_text(o) for o in (q.get('optionsEn') or [])]
    q['optionsEn'] = opts_en
    q['options_en'] = opts_en

    opts_hi = [clean_hindi_text(o) for o in (q.get('optionsHi') or [])]
    q['optionsHi'] = opts_hi
    q['options_hi'] = opts_hi

    pos_marks = q.get('positiveMarks', q.get('positive_marks', 2.0))
    q['positiveMarks'] = pos_marks
    q['positive_marks'] = pos_marks
    q['q_marks'] = pos_marks

    neg_marks = q.get('negativeMarks', q.get('negative_marks', 0.0))
    q['negativeMarks'] = neg_marks
    q['negative_marks'] = neg_marks
    q['q_negative_marks'] = neg_marks

    q_num = q.get('questionNumber', q.get('q_number', 1))
    q['questionNumber'] = q_num
    q['q_number'] = q_num

    return q

def run_step1_clean():
    print("Executing Step 1: Deterministic Cleanup on tests/teaching/tgt_pgt_geography...")
    json_files = sorted(glob.glob(os.path.join(GEO_DIR, "**/*.json"), recursive=True))

    total_files = len(json_files)
    total_qs = 0

    for fp in json_files:
        with open(fp, 'r', encoding='utf-8') as f:
            data = json.load(f)

        questions = data.get('questions', [])
        cleaned_questions = []
        for q in questions:
            total_qs += 1
            cq = sync_question_keys(q)
            cleaned_questions.append(cq)

        data['questions'] = cleaned_questions
        with open(fp, 'w', encoding='utf-8') as out_f:
            json.dump(data, out_f, ensure_ascii=False, indent=2)

    print(f"Completed Step 1 on {total_files} files ({total_qs} total questions).")

if __name__ == "__main__":
    run_step1_clean()
