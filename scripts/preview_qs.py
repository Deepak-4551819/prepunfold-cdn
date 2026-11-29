import json

def preview_q(ch_file, q_idx):
    with open('tests/teaching/tgt_pgt_economics/topic_tests/' + ch_file, 'r', encoding='utf-8') as f:
        d = json.load(f)
    q = d['questions'][q_idx]
    print(f"\n========================================================")
    print(f"=== {ch_file} Question {q['questionNumber']} ===")
    print(f"========================================================")
    print(f"Subtopic: {q['sectionTitleEn']} / {q['sectionTitleHi']}")
    print(f"Tag: {q['pyqTag']} ({q['examYear']})")
    print(f"EN: {q['questionTextEn']}")
    print(f"HI: {q['questionTextHi']}")
    print(f"Options EN: {q['optionsEn']}")
    print(f"Options HI: {q['optionsHi']}")
    print(f"Correct: {q['correctOption']} (index: {q['correct_index']})")
    print(f"Expl EN: {q['explanationEn'][:200]}...")
    print(f"Expl HI: {q['explanationHi'][:200]}...")

preview_q('tgt_pgt_eco_ch01_definition_nature.json', 0)
preview_q('tgt_pgt_eco_ch01_definition_nature.json', 94)
preview_q('tgt_pgt_eco_ch01_definition_nature.json', 101)
preview_q('tgt_pgt_eco_ch02_demand_analysis.json', 49)
preview_q('tgt_pgt_eco_ch02_demand_analysis.json', 78)
preview_q('tgt_pgt_eco_ch02_demand_analysis.json', 127)
preview_q('tgt_pgt_eco_ch02_demand_analysis.json', 310)
