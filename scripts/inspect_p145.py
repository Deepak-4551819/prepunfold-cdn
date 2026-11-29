import fitz

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')
p = doc[144] # page 145
w = p.rect.width
mid = w / 2.0
print(f"Page width: {w}, mid: {mid}")

blocks = p.get_text('blocks')
for b in blocks:
    if b[6] == 0: # text block
        print(f"Block: x0={b[0]:.1f}, y0={b[1]:.1f}, x1={b[2]:.1f}, y1={b[3]:.1f}")
        for l in b[4].splitlines()[:3]:
            print(f"    {l}")
