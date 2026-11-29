import fitz
import re

doc = fitz.open(r'C:\Users\yedde\Downloads\Economics_Chapter-Wise_Solved_Papers_ENGLISH_MEDIUM.pdf')

def check_pages_for_header(pages, keywords):
    for p in pages:
        txt = doc[p-1].get_text()
        for kw in keywords:
            if kw.lower() in txt.lower():
                print(f"=== Page {p} matched '{kw}' ===")
                for line in txt.splitlines():
                    if kw.lower() in line.lower() or re.match(r'^\s*\d{1,3}\.', line):
                        print('  ', line)

print('--- Chapter 3 subtopics ---')
check_pages_for_header([126, 127, 128], ['Indifference Curve Analysis', 'Indifference Curve'])
check_pages_for_header([142, 143, 144], ['Consumer Surplus'])

print('\n--- Chapter 4 subtopics ---')
check_pages_for_header([205, 206, 207], ['Theory of Cost'])

print('\n--- Chapter 5 subtopics ---')
check_pages_for_header([257, 258, 259], ['perfect competition market', 'perfect competition'])
check_pages_for_header([276, 277, 278], ['imperfect competition market', 'imperfect competition'])
