import fitz

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

for pno in range(85, 152):
    txt = doc[pno].get_text()
    if '357.' in txt or '358.' in txt:
        print(f"Found on Page {pno+1}")
        for l in txt.splitlines():
            if any(f"{n}." in l for n in [355, 356, 357, 358, 359]):
                print(f"  {l}")
