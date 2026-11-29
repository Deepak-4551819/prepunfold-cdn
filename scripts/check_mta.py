import json

qs = [
    ('gate_cy/pyq/gate_cy_pyq_2024.json', 11),
    ('gate_ma/pyq/gate_ma_pyq_2023.json', 6),
    ('gate_ph/pyq/gate_ph_pyq_2022.json', 10),
    ('gate_ph/pyq/gate_ph_pyq_2023.json', 11),
    ('gate_ph/pyq/gate_ph_pyq_2023.json', 15),
    ('gate_ph/pyq/gate_ph_pyq_2023.json', 41),
    ('gate_ph/pyq/gate_ph_pyq_2024.json', 7),
    ('gate_ph/pyq/gate_ph_pyq_2024.json', 10),
]

for fp, qnum in qs:
    try:
        with open('tests/gate/' + fp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        for q in d['questions']:
            if q.get('questionNumber') == qnum:
                print(f"{fp} Q{qnum}: Type={q['questionType']}, Correct={q['correctOption']}, NegMarks={q['negativeMarks']}")

                # Apply fix if negativeMarks != 0.0
                if q['negativeMarks'] != 0.0:
                    q['negativeMarks'] = 0.0
                    q['q_negative_marks'] = 0.0

        with open('tests/gate/' + fp, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
    except FileNotFoundError:
        print(f"File not found: {fp}")
