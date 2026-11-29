import fitz, re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def check_diagrams(start_p, end_p, ch_num):
    print(f"\n=== Diagram questions in Ch {ch_num} ===")
    all_text = ""
    for p in range(start_p - 1, end_p):
        txt = doc[p].get_text()
        for l in txt.splitlines():
            m = re.match(r'^\s*(\d{1,3})\.\s*(.*)', l)
            if m:
                qnum = m.group(1)
                qtext = m.group(2)
                if any(w in qtext.lower() for w in ['diagram', 'figure', 'shown below', 'in the picture', 'graph']):
                    print(f"  Q{qnum}: {qtext}")

check_diagrams(86, 152, 3)
check_diagrams(153, 225, 4)
check_diagrams(226, 315, 5)
