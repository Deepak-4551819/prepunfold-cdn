import fitz, re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def extract_chapter_lines(doc, start_p, end_p):
    lines = []
    for p in range(start_p - 1, end_p):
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
                lines.append(s)
    return lines

def test_chapter(start_p, end_p, total_expected, ch_num):
    lines = extract_chapter_lines(doc, start_p, end_p)
    expected_q = 1
    found_qs = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^' + str(expected_q) + r'\.\s*(.*)', line)
        if m:
            found_qs.append((expected_q, i))
            expected_q += 1
            i += 1
            continue
        i += 1

    print(f"Chapter {ch_num} (Pages {start_p}-{end_p}): Found {len(found_qs)}/{total_expected} questions.")
    if len(found_qs) != total_expected:
        missing = set(range(1, total_expected + 1)) - set(q[0] for q in found_qs)
        print(f"  Missing: {sorted(missing)[:20]}")
        # Search for missing numbers
        for miss in sorted(missing)[:5]:
            print(f"  Searching for {miss}:")
            for idx, l in enumerate(lines):
                if re.search(r'\b' + str(miss) + r'\.', l):
                    print(f"    Line {idx}: {l}")

test_chapter(86, 152, 399, 3)
test_chapter(153, 225, 480, 4)
test_chapter(226, 315, 597, 5)
