import fitz
doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

for p in [257, 258, 277, 278]:
    print(f"=== Page {p} ===")
    for l in doc[p-1].get_text().splitlines():
        if '(' in l and ')' in l:
            print("  ", l)
