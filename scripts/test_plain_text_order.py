import fitz, re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def test_chapter_plain(start_p, end_p, total_expected, ch_num):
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

    expected_q = 1
    found_qs = []
    i = 0
    while i < len(all_lines):
        line = all_lines[i]
        m = re.match(r'^' + str(expected_q) + r'\.\s*(.*)', line)
        if m:
            found_qs.append((expected_q, i))
            expected_q += 1
            i += 1
            continue
        i += 1

    print(f"Chapter {ch_num} (Plain text): Found {len(found_qs)}/{total_expected} questions.")
    if len(found_qs) != total_expected:
        missing = set(range(1, total_expected + 1)) - set(q[0] for q in found_qs)
        print(f"  Missing: {sorted(missing)[:20]}")

test_chapter_plain(86, 152, 399, 3)
test_chapter_plain(153, 225, 480, 4)
test_chapter_plain(226, 315, 597, 5)
