import fitz, re, json

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def extract_clean_lines(doc, start_p, end_p):
    all_lines = []
    for p in range(start_p, end_p):
        page = doc[p]
        w = page.rect.width
        mid = w / 2.0
        blocks = page.get_text('blocks')
        left_col = [b for b in blocks if b[4].strip() and b[0] < mid and b[6] == 0]
        right_col = [b for b in blocks if b[4].strip() and b[0] >= mid and b[6] == 0]
        left_col.sort(key=lambda b: b[1])
        right_col.sort(key=lambda b: b[1])

        for b in left_col + right_col:
            for line in b[4].splitlines():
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

lines = extract_clean_lines(doc, 6, 28) # Ch 1: pages 7 to 28
print(f"Total lines: {len(lines)}")

# Sequential question boundary detection
expected_q = 1
max_q = 145
q_blocks = [] # (q_num, start_line_idx)

i = 0
while i < len(lines):
    line = lines[i]
    # Check for expected_q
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

lines_ch2 = extract_clean_lines(doc, 28, 85) # Ch 2: pages 29 to 85
print(f"Total lines Ch 2: {len(lines_ch2)}")

expected_q = 1
max_q = 311
q_blocks_ch2 = []

i = 0
while i < len(lines_ch2):
    line = lines_ch2[i]
    m = re.match(r'^' + str(expected_q) + r'\.\s*(.*)', line)
    if m:
        q_blocks_ch2.append((expected_q, i))
        expected_q += 1
        i += 1
        continue
    i += 1

print(f"Ch 2: Found {len(q_blocks_ch2)} sequential questions. Last expected: {expected_q}")
if q_blocks_ch2:
    print(f"Ch 2 First 10: {[q[0] for q in q_blocks_ch2[:10]]}")
    print(f"Ch 2 Last 10: {[q[0] for q in q_blocks_ch2[-10:]]}")


