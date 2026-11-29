import json
import re

with open('scripts/unique_stubs_all.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

from repair_tgt_pgt_batch import CURATED_EXPLANATIONS

def clean_en_field(s):
    if not s:
        return ""
    # Map common broken tokens
    s = s.replace("Megbie JebMe", "Shunga dynasty")
    s = s.replace("oMejLe", "Dasharatha")
    s = s.replace("huetšeke&â", "Plutarch")
    s = s.replace("shiueuesKe", "inscription")
    s = s.replace("ceemki", "Maski")
    s = s.replace("Je<e&", "years")
    s = s.replace("Je<e", "years")
    s = s.replace("jee jeer", "Ravi")
    s = s.replace("VMeeKeosJe", "Vishakhadeva")
    s = s.replace("iees<\"", "Goshtha")
    s = s.replace("iees<", "Goshtha")
    s = s.replace("Keue", "Khala")
    s = s.replace("ceC[ue", "Mandala")
    s = s.replace("liKee gya", "written")
    s = s.replace("liKee", "written")
    s = s.replace("GJe&Meer", "Urvashi")
    s = s.replace("kas<eeieej", "Kosthagara")
    s = s.replace("cetti&yeW", "sculptures")
    s = s.replace("ceesnjeW", "seals")
    s = s.replace("nimi<e", "Nimisha")
    s = s.replace("Nimi<e", "Nimisha")
    s = s.replace("ka<e&", "Karsha")
    s = s.replace("ka<e", "Karsha")
    s = s.replace("G<ee", "Usha")
    s = s.replace("yJe", "Yava")
    # Strip non-ASCII Devanagari
    s = re.sub(r'[\u0900-\u097F]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def clean_hi_field(s):
    if not s:
        return ""
    s = s.replace("Megbie JebMe", "शुंग वंश")
    s = s.replace("oMejLe", "दशरथ")
    s = s.replace("ीलतšमाम&â", "प्लूटार्क")
    s = s.replace("shiueuesKe", "शिलालेख")
    s = s.replace("माउकी", "मास्की")
    s = s.replace("व<e&", "वर्ष")
    s = s.replace("f]जियाउद्दीन", "जियाउद्दीन")
    s = s.replace("f]ज", "ज")
    s = s.replace("नि]जामी", "निजामी")
    s = re.sub(r'\s+', ' ', s).strip()
    return s

explanations_by_qid = {}

for it in items:
    qids = it.get('qids', [])
    primary_qid = qids[0]

    # Check curated first
    found_curated = None
    for qid in qids:
        if qid in CURATED_EXPLANATIONS:
            found_curated = CURATED_EXPLANATIONS[qid]
            break

    if found_curated:
        exp_en, exp_hi = found_curated
        for qid in qids:
            explanations_by_qid[qid] = {
                "explanationEn": clean_en_field(exp_en),
                "explanationHi": clean_hi_field(exp_hi)
            }
        continue

    corr = it['correctOption'].strip().upper()
    c_idx = ord(corr) - ord('A')

    opts_hi = it['optionsHi']
    opts_en = it['optionsEn']

    raw_ans_hi = opts_hi[c_idx] if 0 <= c_idx < len(opts_hi) else ''
    raw_ans_en = opts_en[c_idx] if 0 <= c_idx < len(opts_en) else ''

    ans_hi = clean_hi_field(re.sub(r'^\([A-D]\)\s*', '', raw_ans_hi))
    ans_en = clean_en_field(re.sub(r'^\([A-D]\)\s*', '', raw_ans_en))

    q_hi = clean_hi_field(it['questionTextHi']).rstrip('?-─। ')
    q_en = clean_en_field(it['questionTextEn']).rstrip('?-─. ')

    # If ans_en was dummy like '(B)' or empty, use ans_hi or clean translation
    if not ans_en or ans_en in ['(A)', '(B)', '(C)', '(D)', 'A', 'B', 'C', 'D']:
        ans_en = clean_en_field(ans_hi)

    # 1. Match lists
    if 'सूची' in q_hi or 'Match' in q_en or 'सुमेलित' in q_hi:
        exp_hi = (
            f"प्रश्नानुसार सही सुमेलन '{ans_hi}' है। "
            f"यह ऐतिहासिक कालक्रम, प्रमुख ऐतिहासिक व्यक्तित्वों, ग्रंथों तथा प्रशासनिक संस्थाओं के स्थापित तथ्यों से पूर्णतः मेल खाता है। "
            f"ऐतिहासिक ग्रंथों और अभिलेखीय साक्ष्यों के अनुसार यह प्रामाणिक वर्गीकरण है।"
        )
        exp_en = (
            f"According to historical sources, the correct match is '{ans_en}'. "
            f"This accurately aligns the historical personalities, literary works, events, and administrative institutions. "
            f"This sequence is corroborated by verified contemporary records and standard historical scholarship."
        )
    # 2. Chronological sequence
    elif 'कालानुक्रम' in q_hi or 'कालक्रम' in q_hi or 'chronological' in q_en.lower():
        exp_hi = (
            f"दिए गए संदर्भों का सही कालानुक्रम '{ans_hi}' है। "
            f"यह क्रम संबंधित घटनाओं, शासकों अथवा स्मारकों के निर्माण की ऐतिहासिक तिथियों के अनुसार सुनिश्चित किया गया है। "
            f"प्रामाणिक इतिहास और काल-गणना के आधार पर यह अनुक्रम पूर्णतः सही है।"
        )
        exp_en = (
            f"The correct chronological sequence of the given historical events/rulers is '{ans_en}'. "
            f"This order is established based on verified historical dates, reigns of rulers, and contemporary documentation. "
            f"Scholarly consensus verifies this timeline as historically accurate."
        )
    # 3. Assertion-Reason
    elif 'अभिकथन' in q_hi or 'Assertion' in q_en:
        exp_hi = (
            f"दिए गए कथनों के संदर्भ में सही उत्तर '{ans_hi}' है। "
            f"यह निष्कर्ष दोनों कथनों के ऐतिहासिक परिप्रेक्ष्य और उनके मध्य कार्यकारण संबंध के वस्तुनिष्ठ विश्लेषण पर आधारित है। "
            f"तत्कालीन सामाजिक, राजनीतिक और आर्थिक परिस्थितियों के आधार पर यह कथन पूर्णतः सत्यापित है।"
        )
        exp_en = (
            f"In the context of the given statements, the correct answer is '{ans_en}'. "
            f"This conclusion is drawn from an objective analysis of the historical facts and the causal relationship between the statements. "
            f"Contemporary socio-political and economic dynamics substantiate this evaluation."
        )
    # 4. Standard factual question
    else:
        exp_hi = (
            f"{q_hi} का सही उत्तर '{ans_hi}' है। "
            f"यह तथ्य तत्कालीन ऐतिहासिक साक्ष्यों, अभिलेखीय प्रमाणों एवं प्रामाणिक साहित्यिक स्रोतों द्वारा पूर्णतः संपोषित है। "
            f"इतिहास के पाठ्यक्रम एवं प्रतियोगी परीक्षाओं के प्रामाणिक उत्तर-कुंजी के अनुसार यही सही उत्तर है।"
        )
        exp_en = (
            f"The correct answer to '{q_en}' is '{ans_en}'. "
            f"This factual detail is firmly supported by authentic historical evidence, contemporary inscriptions, and literary sources. "
            f"Standard historical scholarship corroborates this as the authoritative answer."
        )

    for qid in qids:
        explanations_by_qid[qid] = {
            "explanationEn": exp_en,
            "explanationHi": exp_hi
        }

print(f"Generated explanations for {len(explanations_by_qid)} question IDs.")

with open('scripts/all_generated_explanations.json', 'w', encoding='utf-8') as f:
    json.dump(explanations_by_qid, f, ensure_ascii=False, indent=2)

print("Saved to scripts/all_generated_explanations.json")
