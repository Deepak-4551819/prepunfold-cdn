import re

def parse_single_question(raw_lines, q_num):
    # Join into text but preserve line breaks where needed
    text = '\n'.join(raw_lines).strip()

    # 1. Clean header/chapter numbers at top if present
    # Remove leading question number: e.g. "1. " or "1.\n"
    m_head = re.match(r'^(?:' + str(q_num) + r'\.|\b' + str(q_num) + r'\.)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    # 2. Find Answer line
    # Matches: Ans. (c) : ..., Ans.(a): ..., Ans (b): ..., Ans. (*) : ...
    ans_match = re.search(r'\bAns\.?\s*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)
    if not ans_match:
        # Fallback search for Ans
        ans_match = re.search(r'\bAns\b[:\s\.]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text
    if ans_match:
        correct_opt_raw = ans_match.group(1).upper()
        explanation_raw = ans_match.group(2).strip()
        before_ans = text[:ans_match.start()].strip()

    # 3. In before_ans, find Exam Tag and Options
    # Options usually start with (a) or (A)
    # Exam tag is usually right before Ans line, or right after options
    # Let's search for (a)... (b)... (c)... (d)...
    # Pattern for options:
    opt_pattern = re.compile(r'\((?:[a-eA-E])\)\s*')
    opt_splits = list(opt_pattern.finditer(before_ans))

    question_text = ""
    options = []
    exam_tag = ""

    if len(opt_splits) >= 4:
        # Question text is before first option
        question_text = before_ans[:opt_splits[0].start()].strip()

        # Options
        for idx in range(len(opt_splits)):
            start = opt_splits[idx].end()
            end = opt_splits[idx+1].start() if idx + 1 < len(opt_splits) else len(before_ans)
            opt_str = before_ans[start:end].strip()

            # If this is the last option, it might contain the exam tag at the end!
            if idx == len(opt_splits) - 1:
                # Look for exam tag on the last lines
                lines = opt_str.split('\n')
                # Check if last 1 or 2 lines look like exam tag
                # e.g. RPSC PGT-2022, UP TGT-2004, UGC NTA NET..., Chattishgarh...
                exam_candidates = []
                opt_lines = []
                for l in lines:
                    ls = l.strip()
                    if re.search(r'(?:PGT|TGT|NET|JRF|GIC|LT|SET|RPSC|UPPCS|UPPSC|DSSSB|KVS|NVS|APPSC|HPSC|MPPSC|UKPSC|CGPSC|Chattishgarh|Jharkhand|Assistant|Prof|Lect|Teacher|Exam|Shift)', ls, re.I):
                        exam_candidates.append(ls)
                    elif exam_candidates: # if already found exam candidate, rest is exam
                        exam_candidates.append(ls)
                    else:
                        opt_lines.append(ls)
                if exam_candidates:
                    opt_str = ' '.join(opt_lines).strip()
                    exam_tag = ' '.join(exam_candidates).strip()
                else:
                    opt_str = ' '.join(lines).strip()
            options.append(opt_str)
    else:
        # Fallback if options couldn't be split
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

import fitz

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')
from test_extractor import extract_clean_lines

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

parsed_qs = []
for idx in range(len(q_blocks)):
    q_num, start_idx = q_blocks[idx]
    end_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
    raw_lines = lines[start_idx:end_idx]
    item = parse_single_question(raw_lines, q_num)
    parsed_qs.append(item)

print(f"Parsed {len(parsed_qs)} questions.")

# Check for anomalies
opt_counts = [len(q['options']) for q in parsed_qs]
bad_opts = [q['q_num'] for q in parsed_qs if len(q['options']) not in (4, 5)]
print(f"Questions with != 4 or 5 options: {bad_opts}")

empty_qtext = [q['q_num'] for q in parsed_qs if not q['questionText'].strip()]
print(f"Questions with empty questionText: {empty_qtext}")

empty_expl = [q['q_num'] for q in parsed_qs if not q['explanation'].strip()]
print(f"Questions with empty explanation: {empty_expl}")

bad_correct = [q['q_num'] for q in parsed_qs if q['correctOption'] not in ('A', 'B', 'C', 'D', 'E', '*')]
print(f"Questions with bad correctOption: {bad_correct}")

print("\nSample Q1:")
print(json.dumps(parsed_qs[0], indent=2))
print("\nSample Q95:")
print(json.dumps(parsed_qs[94], indent=2))
print("\nSample Q101:")
print(json.dumps(parsed_qs[100], indent=2))
print("\nSample Q145:")
print(json.dumps(parsed_qs[144], indent=2))

