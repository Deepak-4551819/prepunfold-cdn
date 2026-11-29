import fitz, re, json

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def extract_chapter_lines(doc, start_p, end_p):
    all_lines = []
    for p in range(start_p - 1, end_p):
        for line in doc[p].get_text().splitlines():
            s = line.strip()
            if not s:
                continue
            if s.isdigit() and len(s) <= 4:
                continue
            if 'TGT/PGT Economics Planner' in s or s == 'YCT':
                continue
            if '@Yctbooks' in s or 'CLICK HERE' in s or 'JOIN' in s:
                continue
            all_lines.append(s)
    return all_lines

def parse_question_block(raw_lines, q_num):
    text = '\n'.join(raw_lines).strip()

    m_head = re.match(r'^(?:' + str(q_num) + r'\.|\b' + str(q_num) + r'\.)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    ans_match = re.search(r'\bAns[\.\-\s:]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text
    if ans_match:
        correct_opt_raw = ans_match.group(1).upper()
        explanation_raw = ans_match.group(2).strip()
        before_ans = text[:ans_match.start()].strip()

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
                exam_candidates = []
                opt_lines = []
                for l in lines_opt:
                    ls = l.strip()
                    if re.search(r'(?:PGT|TGT|NET|JRF|GIC|LT|SET|RPSC|UPPCS|UPPSC|DSSSB|KVS|NVS|APPSC|HPSC|MPPSC|UKPSC|CGPSC|Chattishgarh|Jharkhand|Assistant|Prof|Lect|Teacher|Exam|Shift|Paper)', ls, re.I):
                        exam_candidates.append(ls)
                    elif exam_candidates:
                        exam_candidates.append(ls)
                    else:
                        opt_lines.append(ls)
                if exam_candidates:
                    opt_str = ' '.join(opt_lines).strip()
                    exam_tag = ' '.join(exam_candidates).strip()
                else:
                    opt_str = ' '.join(lines_opt).strip()
            options.append(opt_str)

        if len(options) == 5:
            if "answer not known" in options[4].lower() or correct_opt_raw != 'E':
                options = options[:4]
            else:
                options = options[:4]
    else:
        question_text = before_ans
        options = ["(A)", "(B)", "(C)", "(D)"]

    while len(options) < 4:
        options.append(f"Option {chr(ord('A') + len(options))}")
    if len(options) > 4:
        options = options[:4]

    question_text = ' '.join(question_text.split())
    options = [' '.join(opt.split()) for opt in options]
    explanation_raw = ' '.join(explanation_raw.split())
    exam_tag = ' '.join(exam_tag.split())

    return {
        "q_num": q_num,
        "questionText": question_text,
        "options": options,
        "correctOption": correct_opt_raw,
        "examTag": exam_tag,
        "explanation": explanation_raw
    }

def audit_chapter_parsing(start_p, end_p, total_expected, ch_num):
    print(f"\n================ AUDITING CH {ch_num} ================")
    lines = extract_chapter_lines(doc, start_p, end_p)
    expected_q = 1
    q_blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^' + str(expected_q) + r'\.\s*(.*)', line)
        if m:
            q_blocks.append((expected_q, i))
            expected_q += 1
            i += 1
            continue
        i += 1

    parsed_qs = []
    for idx in range(len(q_blocks)):
        q_num, start_idx = q_blocks[idx]
        end_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
        raw_lines = lines[start_idx:end_idx]
        item = parse_question_block(raw_lines, q_num)
        parsed_qs.append(item)

    print(f"Total parsed: {len(parsed_qs)}/{total_expected}")
    bad_opts = [q['q_num'] for q in parsed_qs if len(q['options']) != 4]
    print(f"  bad options count: {bad_opts}")
    empty_q = [q['q_num'] for q in parsed_qs if not q['questionText']]
    print(f"  empty questionText: {empty_q}")
    empty_exp = [q['q_num'] for q in parsed_qs if not q['explanation']]
    print(f"  empty explanation: {empty_exp}")
    disputed = [q['q_num'] for q in parsed_qs if q['correctOption'] == '*']
    print(f"  disputed (*): {disputed}")
    bad_corr = [q['q_num'] for q in parsed_qs if q['correctOption'] not in ('A', 'B', 'C', 'D', '*')]
    print(f"  bad correctOption: {bad_corr}")

audit_chapter_parsing(86, 152, 399, 3)
audit_chapter_parsing(153, 225, 480, 4)
audit_chapter_parsing(226, 315, 597, 5)
