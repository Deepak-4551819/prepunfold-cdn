import fitz, re
doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

print("=== Page 258 questions ===")
for l in doc[257].get_text().splitlines():
    if re.match(r'^\s*\d{1,3}\.', l) or 'Equilibrium of firm' in l:
        print("  ", l)

print("=== Page 277-278 questions ===")
for p in [277, 278]:
    for l in doc[p-1].get_text().splitlines():
        if re.match(r'^\s*\d{1,3}\.', l) or 'Equilibrium of firm' in l:
            print("  ", l)
