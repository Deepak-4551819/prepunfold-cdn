import json

with open('tests/teaching/tgt_pgt_economics/topic_tests/tgt_pgt_eco_ch01_definition_nature.json', 'r', encoding='utf-8') as f:
    d1 = json.load(f)
for q_num in (126, 132):
    q = d1['questions'][q_num - 1]
    print(f"\n--- Ch 1 Q{q_num} ---")
    print("Q:", q['questionTextEn'])
    print("Opts:", q['optionsEn'])
    print("Ans:", q['correctOption'])
    print("Expl:", q['explanationEn'])

with open('tests/teaching/tgt_pgt_economics/topic_tests/tgt_pgt_eco_ch02_demand_analysis.json', 'r', encoding='utf-8') as f:
    d2 = json.load(f)
for q_num in (44, 45, 118, 152, 165, 292):
    q = d2['questions'][q_num - 1]
    print(f"\n--- Ch 2 Q{q_num} ---")
    print("Q:", q['questionTextEn'])
    print("Opts:", q['optionsEn'])
    print("Ans:", q['correctOption'])
    print("Expl:", q['explanationEn'])
