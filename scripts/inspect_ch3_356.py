import fitz, re
from test_ch3_4_5_parse import extract_chapter_lines

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')
lines = extract_chapter_lines(doc, 86, 152)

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

print(f"Stopped at expected_q = {expected_q}")
last_q, last_idx = found_qs[-1]
print(f"Last found was Q{last_q} at line {last_idx}: {lines[last_idx]}")
print("Lines after that:")
for j in range(last_idx, min(len(lines), last_idx + 40)):
    print(f"  {j}: {repr(lines[j])}")
