import pymupdf
import re
import sys
sys.path.insert(0, 'scripts')
from parse_tgt_pgt_geography import clean_page

doc = pymupdf.open(r"C:\Users\yedde\Downloads\GEOGRAPHY CHAPTER-WISE SOLVED PAPERS.pdf")

# Let's inspect page numbers and questions for Chapter 2 (pages 15 to 70)
# In PDF 0-indexed: 14 to 69
subtopic_pages = [
    (15, 21, "sub_01_solar_system", "(i) Solar System — Introduction", "(i) सौर मण्डल — परिचय"),
    (22, 27, "sub_02_origin_of_earth", "(ii) Origin of the Earth (Kant, Laplace, Jeans)", "(ii) पृथ्वी की उत्पत्ति (कांट, लाप्लास, जेम्स जीन्स)"),
    (28, 30, "sub_03_earth_motions", "(iii) Rotation, Revolution & Inclination of Earth", "(iii) पृथ्वी का परिभ्रमण, परिक्रमण एवं झुकाव"),
    (31, 31, "sub_04_eclipses", "(iv) Solar and Lunar Eclipses", "(iv) सूर्य ग्रहण और चन्द्र ग्रहण"),
    (32, 35, "sub_05_latitude_longitude", "(v) Latitude and Longitude", "(v) अक्षांश एवं देशान्तर"),
    (36, 70, "sub_06_gis_gps_time", "(vi) GIS, GPS, Prime Meridian, IDL & Time", "(vi) भौगोलिक सूचना प्रणाली, जी.पी.एस., प्रधान मध्याह्न व समय"),
]

for sp, ep, sid, ten, thi in subtopic_pages:
    txt = "\n".join([clean_page(doc, p-1) for p in range(sp, ep+1)])
    ans_m = list(re.finditer(r'(?:^|\n)\s*Ans\s*[\.:-]*\s*\(?([a-eA-E\*])\)?', txt))
    print(f"{sid}: pages {sp}-{ep} | found {len(ans_m)} Ans boundaries")
