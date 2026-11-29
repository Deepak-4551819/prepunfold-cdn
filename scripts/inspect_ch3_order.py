import fitz

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

for pno in range(143, 148): # pages 144 to 148
    print(f"\n================ PAGE {pno+1} ================")
    txt = doc[pno].get_text()
    for l in txt.splitlines():
        if any(f"{n}." in l for n in [355, 356, 357, 358, 359]):
            print(f"  P{pno+1}: {l}")
