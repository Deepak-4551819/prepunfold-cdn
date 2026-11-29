import fitz
import re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def extract_page_blocks(page):
    w = page.rect.width
    mid = w / 2.0
    blocks = page.get_text('blocks')
    left_col = [b for b in blocks if b[4].strip() and b[0] < mid and b[6] == 0]
    right_col = [b for b in blocks if b[4].strip() and b[0] >= mid and b[6] == 0]
    left_col.sort(key=lambda b: b[1])
    right_col.sort(key=lambda b: b[1])

    clean_lines = []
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
            clean_lines.append(s)
    return clean_lines

all_lines = []
for p in range(6, 28): # pages 7 to 28
    lines = extract_page_blocks(doc[p])
    all_lines.extend(lines)

print(f"Total lines extracted: {len(all_lines)}")

# Let's inspect how questions start
q_starts = []
for i, line in enumerate(all_lines):
    m = re.match(r'^(\d{1,3})\.\s*(.*)', line)
    if m:
        num = int(m.group(1))
        rest = m.group(2)
        q_starts.append((num, i, rest))

print(f"Total question number matches: {len(q_starts)}")
nums = [q[0] for q in q_starts]
print("Numbers found in order:", nums[:30])
print("Last numbers found:", nums[-20:])

missing = set(range(1, 146)) - set(nums)
print(f"Missing from 1..145: {sorted(missing)}")
# Look around Q94
for i, l in enumerate(all_lines):
    if re.match(r'^(93|94|96)\.', l):
        print(f"=== Found {l} at line {i} ===")
        for j in range(i, min(len(all_lines), i+35)):
            print(f"  {j}: {all_lines[j]}")

