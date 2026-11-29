import pymupdf, re
from build_tgt_pgt_eco_ch09_ch11 import parse_question_block

doc = pymupdf.open(r"C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf")

def extract_chapter_lines(doc, start_page_1based, end_page_1based):
    all_lines = []
    for p in range(start_page_1based - 1, end_page_1based):
        lines = [l.strip() for l in doc[p].get_text().splitlines() if l.strip()]
        skip_next_if_digit = False
        for l in lines:
            if 'TGT/PGT Economics Planner' in l:
                skip_next_if_digit = True
                continue
            if skip_next_if_digit and l.isdigit():
                skip_next_if_digit = False
                continue
            skip_next_if_digit = False
            if l == 'YCT' or '@Yctbooks' in l or 'CLICK HERE' in l or 'JOIN' in l:
                continue
            all_lines.append(l)
    return all_lines

def extract_q_blocks(lines, skips=[]):
    expected_q = 1
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^[\*#]?\s*(\d+)\.?(?:\s|$)', line)
        if m:
            num = int(m.group(1))
            for s_from, s_to in skips:
                if expected_q == s_from and num == s_to:
                    expected_q = s_to
            if num == expected_q:
                has_opt = False
                for j in range(i + 1, min(i + 150, len(lines))):
                    if re.search(r'(?:^|\s)\([a-d]\)', lines[j]):
                        has_opt = True
                        break
                    m_next = re.match(r'^[\*#]?\s*' + str(num + 1) + r'\.?(?:\s|$)', lines[j])
                    if m_next:
                        break
                if has_opt:
                    blocks.append((num, i))
                    expected_q = num + 1
        i += 1
    return blocks

EXAM_PATTERN = re.compile(r'\b(?:PGT|TGT|NET|JRF|GIC|LT|SET|RPSC|UPPCS|UPPSC|DSSSB|KVS|NVS|APPSC|HPSC|MPPSC|UKPSC|CGPSC|Assistant|Prof|Lect|Teacher|Exam|Shift|Paper|Uttarakhand|Jharkhand|Chattishgarh|WBPSC|SSB)\b', re.I)

from build_tgt_pgt_eco_ch09_ch11 import clean_english_text

def parse_question_block_fixed(raw_lines, orig_q_num, seq_q_num):
    text = '\n'.join(raw_lines).strip()
    m_head = re.match(r'^(?:[\*#]?\s*' + str(orig_q_num) + r'\.|\b' + str(orig_q_num) + r'\.)\s*', text)
    if m_head:
        text = text[m_head.end():].strip()

    correct_opt_raw = 'A'
    explanation_raw = ''
    before_ans = text

    strict_ans = re.search(r'\bAns[\.\-\s:]*\(?([a-eA-E\*])\)?\s*[:\-\.]?\s*(.*)', text, re.DOTALL)
    if strict_ans:
        correct_opt_raw = strict_ans.group(1).upper()
        explanation_raw = strict_ans.group(2).strip()
        before_ans = text[:strict_ans.start()].strip()
    elif re.search(r'\([a-eA-E]\)\s*:', text):
        m_fallback = re.search(r'(?:^|\n)\s*\(([a-eA-E])\)\s*[:\-\.]\s*(.*)', text, re.DOTALL)
        if m_fallback:
            correct_opt_raw = m_fallback.group(1).upper()
            explanation_raw = m_fallback.group(2).strip()
            before_ans = text[:m_fallback.start()].strip()

    opt_pattern_line = re.compile(r'(?:^|\n)\s*\(([a-e])\)\s*')
    opt_splits = list(opt_pattern_line.finditer(before_ans))

    if len(opt_splits) < 4:
        opt_pattern_inline = re.compile(r'(?:^|\s)\(([a-e])\)\s*')
        opt_splits = list(opt_pattern_inline.finditer(before_ans))

    question_text = ''
    options = []
    exam_tag = ''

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
                    if EXAM_PATTERN.search(ls):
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
            if correct_opt_raw == 'E':
                options[3] = options[4]
                correct_opt_raw = 'D'
            options = options[:4]
    else:
        question_text = before_ans
        options = ['(A)', '(B)', '(C)', '(D)']

    while len(options) < 4:
        options.append(f"Option {chr(ord('A') + len(options))}")
    if len(options) > 4:
        options = options[:4]

    question_text = clean_english_text(' '.join(question_text.split()))
    options = [clean_english_text(' '.join(opt.split())) for opt in options]
    explanation_raw = clean_english_text(' '.join(explanation_raw.split()))
    exam_tag = clean_english_text(' '.join(exam_tag.split()))

    return {
        'seq_q_num': seq_q_num,
        'orig_q_num': orig_q_num,
        'questionText': question_text,
        'options': options,
        'correctOption': correct_opt_raw,
        'examTag': exam_tag,
        'explanation': explanation_raw
    }

def inspect_issues(lines, blocks, ch_name):
    print(f"=== ALL ISSUES IN {ch_name} ===")
    issues = []
    for idx, (orig_num, line_idx) in enumerate(blocks):
        seq_num = idx + 1
        next_line_idx = blocks[idx + 1][1] if idx + 1 < len(blocks) else len(lines)
        raw_lines = lines[line_idx:next_line_idx]
        q = parse_question_block_fixed(raw_lines, orig_num, seq_num)
        opts = q['options']
        has_opt_err = len(opts) != 4 or any(not o for o in opts)
        has_ans_err = q['correctOption'] not in ['A', 'B', 'C', 'D']
        if has_opt_err or has_ans_err:
            issues.append((orig_num, q['correctOption'], opts))
            print(f"Q{orig_num} (Seq {seq_num}): CorrectOpt={q['correctOption']}, Opts={opts}")
    print(f"Total issues in {ch_name}: {len(issues)}")

lines12 = extract_chapter_lines(doc, 516, 566)
blocks12 = extract_q_blocks(lines12, skips=[(323, 333)])
inspect_issues(lines12, blocks12, "CH12")

lines13 = extract_chapter_lines(doc, 567, 585)
blocks13 = extract_q_blocks(lines13, skips=[])
inspect_issues(lines13, blocks13, "CH13")
