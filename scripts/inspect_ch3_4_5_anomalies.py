import fitz, json
from test_ch3_4_5_blocks import extract_chapter_lines, parse_question_block
import re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def inspect_qs(start_p, end_p, target_nums, ch_name):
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

    for t in target_nums:
        idx = t - 1
        s = q_blocks[idx][1]
        e = q_blocks[idx+1][1] if idx+1 < len(q_blocks) else len(lines)
        print(f"\n================ {ch_name} Q{t} ================")
        print('\n'.join(lines[s:e]))

inspect_qs(86, 152, [20, 97, 163], "Ch 3")
inspect_qs(153, 225, [178, 275, 389, 390], "Ch 4")
inspect_qs(226, 315, [100, 500], "Ch 5")
