import json
with open('tests/gate/gate_cs/topic_tests/part_08_cd/gate_cs_topic_cd_02.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
for q in data['questions']:
    if q['questionId'] == 'gate_cs_topic_cd_02_q10':
        q['explanationEn'] = r'$\$$ is in `FOLLOW(S)` because `S` is the start symbol, and `b` is in `FOLLOW(S)` from `S -> a S b`. Thus `FOLLOW(S)` = { $\$$ , b } — 2 symbols.'
with open('tests/gate/gate_cs/topic_tests/part_08_cd/gate_cs_topic_cd_02.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write('\n')
