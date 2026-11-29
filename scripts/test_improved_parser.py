import re, json, fitz
from test_extractor import extract_clean_lines

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')
lines = extract_clean_lines(doc, 6, 28)

expected_q = 1
q_blocks = []

i = 0
while i < len(lines):
    line = lines[i]
    if expected_q == 95 and "Economics is the science of choice" in line:
        q_blocks.append((95, i))
        expected_q = 96
        i += 1
        continue

    m = re.match(r'^' + str(expected_q) + r'\.\s*(.*)', line)
    if m:
        q_blocks.append((expected_q, i))
        expected_q += 1
        i += 1
        continue
    i += 1

def parse_single_question(raw_lines, q_num):
    text = '\n'.join(raw_lines).strip()

    # Remove leading question number: e.g. "1. " or "1.\n"
    m_head = re.match(r'^(?:' + str(q_num) + r'\.|\b' + str(q_num) + r'\.)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    # Find Answer line: Ans. (c) : ..., Ans. -(b): ..., Ans.(a): ..., Ans (b): ..., Ans. (*) : ...
    ans_match = re.search(r'\bAns[\.\-\s]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text
    if ans_match:
        correct_opt_raw = ans_match.group(1).upper()
        explanation_raw = ans_match.group(2).strip()
        before_ans = text[:ans_match.start()].strip()

    # Options at start of line: (a), (b), (c), (d), (e)
    # We can also handle inline options like "(a) Foo  (b) Bar"
    # First check line-based
    opt_pattern_line = re.compile(r'(?:^|\n)\s*\(([a-e])\)\s*')
    opt_splits = list(opt_pattern_line.finditer(before_ans))

    # If not enough line-based options, fallback to inline
    if len(opt_splits) < 4:
        opt_pattern_inline = re.compile(r'(?:^|\s)\(([a-e])\)\s*')
        opt_splits = list(opt_pattern_inline.finditer(before_ans))


    question_text = ""
    options = []
    exam_tag = ""

    if len(opt_splits) >= 4:
        question_text = before_ans[:opt_splits[0].start()].strip()

        for idx in range(len(opt_splits)):
            start = opt_splits[idx].end()
            end = opt_splits[idx+1].start() if idx + 1 < len(opt_splits) else len(before_ans)
            opt_str = before_ans[start:end].strip()

            if idx == len(opt_splits) - 1:
                # Last option: split off exam tag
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

        # If 5 options, drop dummy (e) Answer not known
        if len(options) == 5:
            if "answer not known" in options[4].lower():
                options = options[:4]
            elif correct_opt_raw == 'E':
                # Map E to D or keep as needed
                options = options[:4]
            else:
                options = options[:4]
    else:
        question_text = before_ans
        options = ["(A)", "(B)", "(C)", "(D)"]

    return {
        "q_num": q_num,
        "questionText": question_text,
        "options": options,
        "correctOption": correct_opt_raw,
        "examTag": exam_tag,
        "explanation": explanation_raw
    }

parsed_qs = []
for idx in range(len(q_blocks)):
    q_num, start_idx = q_blocks[idx]
    end_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
    raw_lines = lines[start_idx:end_idx]
    item = parse_single_question(raw_lines, q_num)
    parsed_qs.append(item)

print(f"Parsed {len(parsed_qs)} questions.")

bad_opts = [q['q_num'] for q in parsed_qs if len(q['options']) != 4]
print(f"Questions with != 4 options: {bad_opts}")

empty_qtext = [q['q_num'] for q in parsed_qs if not q['questionText'].strip()]
print(f"Questions with empty questionText: {empty_qtext}")

empty_expl = [q['q_num'] for q in parsed_qs if not q['explanation'].strip()]
print(f"Questions with empty explanation: {empty_expl}")

bad_correct = [q['q_num'] for q in parsed_qs if q['correctOption'] not in ('A', 'B', 'C', 'D', '*')]
print(f"Questions with bad correctOption: {bad_correct}")
