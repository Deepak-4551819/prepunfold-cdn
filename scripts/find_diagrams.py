import json, re

for ch_name in ['tgt_pgt_eco_ch01_definition_nature.json', 'tgt_pgt_eco_ch02_demand_analysis.json']:
    p = 'tests/teaching/tgt_pgt_economics/topic_tests/' + ch_name
    with open(p, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"=== {ch_name} ===")
    for q in data['questions']:
        txt = q['questionTextEn']
        if re.search(r'\b(figure|diagram|picture|shown below|in the graph|in the given)\b', txt, re.I):
            print(f"Q{q['questionNumber']}: {q['questionTextEn']}")
