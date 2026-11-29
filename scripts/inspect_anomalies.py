import fitz, json, re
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

target_qs = [15, 16, 28, 91, 104, 122, 128]
for target in target_qs:
    idx = target - 1
    start_idx = q_blocks[idx][1]
    end_idx = q_blocks[idx+1][1] if idx + 1 < len(q_blocks) else len(lines)
    print(f"\n================ Q{target} (lines {start_idx}..{end_idx}) ================")
    print('\n'.join(lines[start_idx:end_idx]))
