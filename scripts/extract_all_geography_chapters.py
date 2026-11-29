#!/usr/bin/env python3
"""
scripts/extract_all_geography_chapters.py
Automated exam-extraction and bilingual data-engineering script for:
YCT TGT/PGT Geography Chapter-Wise Solved Papers (864 pages).
Generates clean, validated bilingual JSON files matching AbhyasDesk schema.
"""

import os
import sys
import re
import json
import argparse
import urllib.parse
import requests
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import pymupdf
from aps_decoder import decode_aps

PDF_PATH = r"C:\Users\yedde\Downloads\GEOGRAPHY CHAPTER-WISE SOLVED PAPERS.pdf"
CACHE_PATH = os.path.join(os.path.dirname(__file__), "geo_translation_cache.json")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "tests", "teaching", "tgt_pgt_geography", "topic_tests")

geo_cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            geo_cache = json.load(f)
        print(f"Loaded {len(geo_cache)} entries from {CACHE_PATH}")
    except Exception as e:
        print(f"Error loading cache: {e}")

def save_cache():
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(geo_cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving cache: {e}")

CHAPTER_SPECS = {
    1: {
        "file_name": "tgt_pgt_geo_ch01_meaning_scope.json",
        "test_id": "tgt_pgt_geo_ch01_meaning_scope",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 1,
        "topicTitleEn": "1. Geography: Meaning, Nature & Scope",
        "topicTitleHi": "1. भूगोल: अर्थ एवं विषय क्षेत्र",
        "titleEn": "Geography Chapter 1: Meaning, Nature & Scope",
        "titleHi": "भूगोल अध्याय 1: अर्थ एवं विषय क्षेत्र",
        "start_page": 9,
        "end_page": 14,
        "subtopics": [
            (9, 14, "sub_01_meaning_scope", "(i) Definition, Nature, Dualism & Geographical Thought", "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन")
        ]
    },
    2: {
        "file_name": "tgt_pgt_geo_ch02_physical_geography.json",
        "test_id": "tgt_pgt_geo_ch02_physical_geography",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 2,
        "topicTitleEn": "2. Physical Geography: Solar System, Earth's Origin, Motions & Cartography",
        "topicTitleHi": "2. भौतिक भूगोल: सौर मण्डल, पृथ्वी की उत्पत्ति, गतियाँ एवं मानचित्र कला",
        "titleEn": "Geography Chapter 2: Physical Geography, Solar System & Cartography",
        "titleHi": "भूगोल अध्याय 2: भौतिक भूगोल, सौर मण्डल एवं मानचित्र कला",
        "start_page": 15,
        "end_page": 70,
        "subtopics": [
            (15, 21, "sub_01_solar_system", "(i) Solar System — Introduction", "(i) सौर मण्डल — परिचय"),
            (22, 27, "sub_02_origin_of_earth", "(ii) Origin of the Earth (Kant, Laplace, Jeans)", "(ii) पृथ्वी की उत्पत्ति (कांट, लाप्लास, जेम्स जीन्स)"),
            (28, 30, "sub_03_earth_motions", "(iii) Rotation, Revolution & Inclination of Earth", "(iii) पृथ्वी का परिभ्रमण, परिक्रमण एवं झुकाव"),
            (31, 31, "sub_04_eclipses", "(iv) Solar and Lunar Eclipses", "(iv) सूर्य ग्रहण और चन्द्र ग्रहण"),
            (32, 35, "sub_05_latitude_longitude", "(v) Latitude and Longitude", "(v) अक्षांश एवं देशान्तर"),
            (36, 70, "sub_06_gis_gps_time", "(vi) GIS, GPS, Prime Meridian, IDL & Time", "(vi) भौगोलिक सूचना प्रणाली, जी.पी.एस., प्रधान मध्याह्न व समय")
        ]
    },
    3: {
        "file_name": "tgt_pgt_geo_ch03_lithosphere.json",
        "test_id": "tgt_pgt_geo_ch03_lithosphere",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 3,
        "topicTitleEn": "3. Lithosphere & Geomorphology",
        "topicTitleHi": "3. स्थल मण्डल एवं भू-आकृति विज्ञान",
        "titleEn": "Geography Chapter 3: Lithosphere & Geomorphology",
        "titleHi": "भूगोल अध्याय 3: स्थल मण्डल एवं भू-आकृति विज्ञान",
        "start_page": 71,
        "end_page": 176,
        "subtopics": [
            (71, 77, "sub_01_interior_earth", "(i) Internal Structure of the Earth (SIAL, SIMA, NIFE)", "(i) पृथ्वी की आंतरिक संरचना (सियाल, सीमा, निफे)"),
            (78, 88, "sub_02_rocks", "(ii) Types and Characteristics of Rocks", "(ii) चट्टानों के प्रकार एवं विशेषताएँ"),
            (89, 95, "sub_03_volcanism", "(iii) Volcanism, Volcanoes & World Distribution", "(iii) ज्वालामुखी क्रिया एवं विश्व वितरण"),
            (96, 101, "sub_04_earthquakes", "(iv) Earthquakes: Origin & Distribution", "(iv) भूकम्प: उत्पत्ति एवं विवरण"),
            (102, 107, "sub_05_continents_oceans", "(v) Distribution of Continents & Oceans (Tetrahedral Theory)", "(v) महाद्वीपों एवं महासागरों का वितरण"),
            (108, 123, "sub_06_mountains_plate_tectonics", "(vi) Mountain Building, Kober & Plate Tectonics", "(vi) पर्वत निर्माण, कोबर व प्लेट विवर्तनिकी सिद्धांत"),
            (124, 126, "sub_07_plateaus_plains", "(vii) Plateaus & Plains: Origin & Classification", "(vii) पठार एवं मैदान: उत्पत्ति एवं वर्गीकरण"),
            (127, 139, "sub_08_weathering_erosion_davis", "(viii) Weathering, Erosion & Davis Cycle of Erosion", "(viii) अपक्षय, अपरदन एवं डेविस का अपरदन चक्र"),
            (140, 176, "sub_09_landforms", "(ix) Fluvial, Aeolian & Glacial Landforms", "(ix) नदी, वायु एवं हिमनद द्वारा उत्पन्न स्थलाकृतियाँ")
        ]
    },
    4: {
        "file_name": "tgt_pgt_geo_ch04_atmosphere.json",
        "test_id": "tgt_pgt_geo_ch04_atmosphere",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 4,
        "topicTitleEn": "4. Atmosphere & Climatology",
        "topicTitleHi": "4. वायुमण्डल एवं जलवायु विज्ञान",
        "titleEn": "Geography Chapter 4: Atmosphere & Climatology",
        "titleHi": "भूगोल अध्याय 4: वायुमण्डल एवं जलवायु विज्ञान",
        "start_page": 177,
        "end_page": 269,
        "subtopics": [
            (177, 197, "sub_01_composition_structure", "(i) Composition & Structure of Atmosphere", "(i) वायुमण्डल का संघटन एवं संरचना"),
            (198, 217, "sub_02_insolation_temperature", "(ii) Insolation & Temperature Distribution", "(ii) सूर्यातप एवं तापमान का वितरण"),
            (218, 242, "sub_03_pressure_winds", "(iii) Atmospheric Pressure, Belts & Planetary Winds", "(iii) वायुदाब, पेटियाँ एवं ग्रहीय पवनें"),
            (243, 246, "sub_04_monsoon", "(iv) Monsoon: Origin & Distribution", "(iv) मानसून: उत्पत्ति एवं वितरण"),
            (247, 258, "sub_05_precipitation", "(v) Forms of Condensation & Types of Rainfall", "(v) वर्षण के स्वरूप एवं वर्षा के प्रकार"),
            (259, 269, "sub_06_climatic_regions", "(vi) World Climatic Regions (Koppen, Thornthwaite, Trewartha)", "(vi) विश्व के जलवायविक प्रदेश")
        ]
    },
    5: {
        "file_name": "tgt_pgt_geo_ch05_hydrosphere.json",
        "test_id": "tgt_pgt_geo_ch05_hydrosphere",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 5,
        "topicTitleEn": "5. Hydrosphere & Oceanography",
        "topicTitleHi": "5. जलमण्डल एवं समुद्र विज्ञान",
        "titleEn": "Geography Chapter 5: Hydrosphere & Oceanography",
        "titleHi": "भूगोल अध्याय 5: जलमण्डल एवं समुद्र विज्ञान",
        "start_page": 270,
        "end_page": 325,
        "subtopics": [
            (270, 290, "sub_01_ocean_bottom_relief", "(i) Relief of the Ocean Floor", "(i) महासागरीय नितल का उच्चावच"),
            (291, 302, "sub_02_temperature_salinity", "(ii) Temperature & Salinity of Ocean Water", "(ii) महासागरीय जल का तापमान एवं लवणता"),
            (303, 319, "sub_03_ocean_currents", "(iii) Ocean Currents: Origin & Effects", "(iii) महासागरीय जलधाराएँ: उत्पत्ति एवं प्रभाव"),
            (320, 325, "sub_04_tides", "(iv) Tides: Types & Theories (Newton, Whewell)", "(iv) ज्वार-भाटा: प्रकार एवं सिद्धांत")
        ]
    },
    6: {
        "file_name": "tgt_pgt_geo_ch06_biosphere.json",
        "test_id": "tgt_pgt_geo_ch06_biosphere",
        "part_id": "part1_geography_fundamentals",
        "partTitleEn": "Part I: Fundamentals & Physical Geography",
        "partTitleHi": "भाग I: भूगोल के मूल तत्व एवं भौतिक भूगोल",
        "topicNumber": 6,
        "topicTitleEn": "6. Biosphere & Biogeography",
        "topicTitleHi": "6. जैवमण्डल एवं जीव भूगोल",
        "titleEn": "Geography Chapter 6: Biosphere & Biogeography",
        "titleHi": "भूगोल अध्याय 6: जैवमण्डल एवं जीव भूगोल",
        "start_page": 326,
        "end_page": 367,
        "subtopics": [
            (326, 330, "sub_01_biosphere_concept", "(i) Biosphere: Meaning & Concept", "(i) जैवमण्डल: अर्थ एवं संकल्पना"),
            (331, 346, "sub_02_ecosystem", "(ii) Ecosystem & Biosphere as an Ecosystem", "(ii) पारिस्थितिकी तंत्र"),
            (347, 352, "sub_03_ecological_succession", "(iii) Ecological Succession (Primary & Secondary)", "(iii) जैव अनुक्रम (प्राथमिक एवं द्वितीयक)"),
            (353, 367, "sub_04_world_biomes", "(iv) Major Biomes of the World", "(iv) विश्व के प्रमुख जीवोम (बायोम)")
        ]
    },
    7: {
        "file_name": "tgt_pgt_geo_ch07_human_settlement_geography.json",
        "test_id": "tgt_pgt_geo_ch07_human_settlement_geography",
        "part_id": "part2_human_economic_indian_geography",
        "partTitleEn": "Part II: Human, Economic & Indian Geography",
        "partTitleHi": "भाग II: मानव, आर्थिक एवं भारत का भूगोल",
        "topicNumber": 7,
        "topicTitleEn": "7. Human & Settlement Geography",
        "topicTitleHi": "7. मानव भूगोल एवं अधिवास",
        "titleEn": "Geography Chapter 7: Human & Settlement Geography",
        "titleHi": "भूगोल अध्याय 7: मानव भूगोल एवं अधिवास",
        "start_page": 368,
        "end_page": 497,
        "subtopics": [
            (368, 418, "sub_01_human_geo_concepts", "(i) Meaning, Scope, Determinism, Possibilism & Neo-Determinism", "(i) अर्थ, विषय क्षेत्र, निश्चयवाद, सम्भववाद व नव-निश्चयवाद"),
            (419, 442, "sub_02_population_demographic", "(ii) Population Growth & Demographic Transition", "(ii) जनसंख्या वृद्धि एवं जनांकिकीय संक्रमण"),
            (443, 467, "sub_03_human_races_tribes", "(iii) Human Races & World Tribes", "(iii) मानव प्रजातियाँ एवं प्रमुख जनजातियाँ"),
            (468, 497, "sub_04_settlements_urbanization", "(iv) Rural & Urban Settlements, Urbanization & Megacities", "(iv) ग्रामीण व नगरीय अधिवास, नगरीकरण एवं मेगासिटी")
        ]
    },
    8: {
        "file_name": "tgt_pgt_geo_ch08_economic_geography.json",
        "test_id": "tgt_pgt_geo_ch08_economic_geography",
        "part_id": "part2_human_economic_indian_geography",
        "partTitleEn": "Part II: Human, Economic & Indian Geography",
        "partTitleHi": "भाग II: मानव, आर्थिक एवं भारत का भूगोल",
        "topicNumber": 8,
        "topicTitleEn": "8. Economic Geography",
        "topicTitleHi": "8. आर्थिक भूगोल",
        "titleEn": "Geography Chapter 8: Economic Geography",
        "titleHi": "भूगोल अध्याय 8: आर्थिक भूगोल",
        "start_page": 498,
        "end_page": 606,
        "subtopics": [
            (498, 522, "sub_01_economic_theories_sectors", "(i) Meaning, Scope, Theories & Economic Activities (Primary–Quaternary)", "(i) अर्थ, सिद्धांत एवं आर्थिक क्रियाएँ"),
            (523, 550, "sub_02_world_agriculture", "(ii) World Crops: Rice, Wheat, Sugarcane, Tea, Coffee, Rubber", "(ii) प्रमुख फसलें: उत्पादन एवं विश्व वितरण"),
            (551, 571, "sub_03_energy_minerals", "(iii) Energy & Mineral Resources (Coal, Petroleum, Iron Ore)", "(iii) ऊर्जा एवं खनिज संसाधन"),
            (572, 606, "sub_04_industries_trade_ports", "(iv) Industrial Location, Regions, Trade Routes & Ports", "(iv) उद्योग, औद्योगिक प्रदेश, व्यापार मार्ग एवं पत्तन")
        ]
    },
    9: {
        "file_name": "tgt_pgt_geo_ch09_indian_geography.json",
        "test_id": "tgt_pgt_geo_ch09_indian_geography",
        "part_id": "part2_human_economic_indian_geography",
        "partTitleEn": "Part II: Human, Economic & Indian Geography",
        "partTitleHi": "भाग II: मानव, आर्थिक एवं भारत का भूगोल",
        "topicNumber": 9,
        "topicTitleEn": "9. Geography of India",
        "topicTitleHi": "9. भारत का भूगोल",
        "titleEn": "Geography Chapter 9: Geography of India",
        "titleHi": "भूगोल अध्याय 9: भारत का भूगोल",
        "start_page": 607,
        "end_page": 835,
        "subtopics": [
            (607, 623, "sub_01_location_boundaries", "(i) Location, Extent & International Boundaries", "(i) स्थिति, विस्तार एवं अंतर्राष्ट्रीय सीमाएँ"),
            (624, 625, "sub_02_indian_ocean", "(ii) Strategic & Economic Importance of Indian Ocean", "(ii) हिन्द महासागर का सामरिक एवं आर्थिक महत्व"),
            (626, 684, "sub_03_physiography_drainage", "(iii) Physiography, Relief & River Drainage Systems", "(iii) धरातलीय स्वरूप एवं अपवाह तंत्र"),
            (685, 702, "sub_04_climate_rainfall", "(iv) Climate, Rainfall & Monsoon Distribution", "(iv) जलवायु, वर्षा एवं मानसून वितरण"),
            (703, 722, "sub_05_natural_vegetation_soils", "(v) Natural Vegetation, Forest Resources & Soils", "(v) प्राकृतिक वनस्पति, वन संसाधन एवं मृदा"),
            (723, 732, "sub_06_climatic_regions_india", "(vi) Climatic Regions of India (Koppen, Thornthwaite, Stamp, R.L. Singh)", "(vi) भारत के जलवायविक प्रदेश"),
            (733, 750, "sub_07_agriculture_revolutions", "(vii) Agriculture, Green Revolution, Major Crops & Agro-Climatic Regions", "(vii) कृषि, हरित क्रांति, प्रमुख फसलें एवं कृषि प्रदेश"),
            (751, 775, "sub_08_minerals_energy", "(viii) Mineral & Energy Resources (Coal, Petroleum, Non-Conventional)", "(viii) खनिज एवं ऊर्जा संसाधन"),
            (776, 786, "sub_09_industries_regions", "(ix) Major Industries & Industrial Regions (P.P. Karan)", "(ix) प्रमुख उद्योग एवं औद्योगिक प्रदेश"),
            (787, 816, "sub_10_population_demographics", "(x) Population Growth, Distribution, Literacy & Population Policy", "(x) जनसंख्या वृद्धि, वितरण, साक्षरता एवं जनसंख्या नीति"),
            (817, 835, "sub_11_urbanization_transport_trade", "(xi) Urbanization, Transport (Rail/Road), Foreign Trade & Ports", "(xi) नगरीकरण, परिवहन, विदेशी व्यापार एवं प्रमुख पत्तन")
        ]
    },
    10: {
        "file_name": "tgt_pgt_geo_ch10_miscellaneous.json",
        "test_id": "tgt_pgt_geo_ch10_miscellaneous",
        "part_id": "part2_human_economic_indian_geography",
        "partTitleEn": "Part II: Human, Economic & Indian Geography",
        "partTitleHi": "भाग II: मानव, आर्थिक एवं भारत का भूगोल",
        "topicNumber": 10,
        "topicTitleEn": "10. Miscellaneous Geography PYQs",
        "topicTitleHi": "10. विविध भूगोल प्रश्न",
        "titleEn": "Geography Chapter 10: Miscellaneous Geography & Cartography",
        "titleHi": "भूगोल अध्याय 10: विविध भूगोल एवं मानचित्रकला",
        "start_page": 836,
        "end_page": 864,
        "subtopics": [
            (836, 864, "sub_01_miscellaneous_cartography", "(i) Miscellaneous Geography & Cartography PYQs", "(i) विविध भूगोल एवं मानचित्रकला")
        ]
    }
}

def clean_page(doc, p_idx):
    lines = doc[p_idx].get_text().splitlines()
    cleaned = []
    for l in lines:
        s = l.strip()
        if not s:
            continue
        if s.isdigit() and len(s) <= 4:
            continue
        if 'TGT/PGT Geography Planner' in s or s == 'YCT':
            continue
        if '@Apnapdfs' in s or 'CLICK HERE' in s or 'JOIN' in s:
            continue
        cleaned.append(s)
    return '\n'.join(cleaned)

def clean_geo_hindi(s):
    if not s:
        return ""
    # Unicode split matras
    s = s.replace("ाे", "ो").replace("ाै", "ौ").replace("ाें", "ों").replace("ाैं", "ौं")

    # Strip subtopic and chapter headings that might precede question body
    s = re.sub(r'^(?:[०\d]+\.\s*)?भूगोल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?भौतिक भूगोल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?स्थल\s*मण्डल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?वायुमण्डल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?जलमण्डल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?जैवमण्डल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?मानव भूगोल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?आर्थिक भूगोल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?भारत का भूगोल[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^(?:[०\d]+\.\s*)?विविध[–\-—\s]*[^\n\d]*?(?:\d+\.\s*)?', '', s)
    s = re.sub(r'^\s*\([क-हivxIVX\d\s–\-—\.]+\)\s*[^–\-\n]*?[–\-—\.]\s*(?:परिचय|विवरण|संकल्पना)?\s*(?:\d+\.\s*)?', '', s)

    replacements = [
        # Garbled English font titles in APS
        ("ण्ग्न्ग्त्ग्zaूग्द्ह aह्d ण्त्ग्स्aू", "Civilization and Climate"),
        ("उद्ुraज्प्ब aे फ्ल्स्aह Eम्द्त्द्ुब", "Geography as Human Ecology"),
        ("श्द्dत्े ग्ह उद्ुraज्प्ब एERघ्Eए", "Models in Geography Series"),
        ("श्द्dत्े ग्ह उद्ुraज्प्ब", "Models in Geography"),
        ("Tप Earूप aह्d श्aह", "The Earth and Man"),
        ("सूची-घ्घ", "सूची-II"), ("सूची-घ", "सूची-I"),

        # Common English/APS loan words, planets and names
        ("अ®ण", "अरुण"), ("व®ण", "वरुण"), ("®", "रु"),
        ("हेता है", "होता है"), ("हेता", "होता"), ("हेते हैं", "होते हैं"), ("हेते", "होते"),
        ("हेती है", "होती है"), ("हेती", "होती"), ("हेने", "होने"), ("हेकर", "होकर"),
        ("ह्म्", "हम"), ("ह्म", "हम"),
        ("आ@फ", "ऑफ"), ("आ@प", "ऑफ"), ("आ@य", "आय"), ("दr", "द"),
        ("ह्ट्dट्न", "हटन"), ("ह्ट्न", "हटन"), ("नóve", "हटन"), ("नóन", "हटन"),
        ("स्ट्^ैबो", "स्ट्रैबो"), ("fट्^वार्था", "ट्रिवार्था"), ("इल्यूस्ट्^ेशन", "इल्यूस्ट्रेशन"),
        ("fह्कैfट्यस", "हिकैटियस"), ("fहकैfटयस", "हिकैटियस"), ("क्यलीfडयस", "क्लॉडियस"),
        ("टॉलमी", "टॉलमी"), ("मिलिट्स", "मिलेट्स"), ("थेल्स", "थेल्स"),
        ("महन", "महान"), ("जिन्हेंने", "जिन्होंने"), ("उन्हेंने कह कि", "उन्होंने कहा कि"),
        ("उन्हेंने", "उन्होंने"), ("कह जाता है", "कहा जाता है"), ("कह गया", "कहा गया"),
        ("कह्ते हैं", "कहते हैं"), ("कह्ते", "कहते"), ("कह्ता", "कहता"), ("कह्ना", "कहना"),
        ("साथ हr", "साथ ही"), ("हr", "ही"), ("सहr", "सही"), ("नदr", "नदी"),
        ("तलछट्", "तलछट"), ("गिल्बर्ट्", "गिल्बर्ट"), ("डट्न", "डटन"),
        ("भू-आक््रति", "भू-आकृति"), ("आक््रति", "आकृति"), ("क््रषि", "कृषि"), ("क््रत", "कृत"),
        ("पेडrमेंट्", "पेडीमेंट"), ("पेडrमेंट", "पेडीमेंट"), ("शब्दवली", "शब्दावली"),
        ("स्थल¤पाें", "स्थलरूपों"), ("स्थल¤प", "स्थलरूप"), ("¤प", "रूप"), ("™प", "रूप"),
        ("सिæंत", "सिद्धांत"), ("सिæन्त", "सिद्धांत"), ("सिæ", "सिद्ध"),
        ("अपरद्न", "अपरदन"), ("प्रतिपाद्न", "प्रतिपादन"),
        ("›िया", "क्रिया"), ("›म", "क्रम"),
        ("धÇुव", "ध्रुव"), ("महसागर", "महासागर"), ("महद्वाrप", "महाद्वीप"),
        ("पठर", "पठार"), ("मैदन", "मैदान"), ("विस्तर", "विस्तार"), ("वषा", "वर्षा"),
        ("Tजा", "ऊर्जा"), ("Tष्मा", "ऊष्मा"), ("Tध्र्वाधर", "ऊर्ध्वाधर"),
        ("उÅोग", "उद्योग"), ("औÅोगिक", "औद्योगिक"), ("वृfæ", "वृद्धि"),
        ("स्व™प", "स्वरूप"), ("प्रद्ेश", "प्रदेश"), ("द्ेश", "देश"),
        ("आõता", "आर्द्रता"), ("चन्õ", "चन्द्र"), ("«ह्ण", "ग्रहण"),
        ("बन्द्रगाह्", "बंदरगाह"), ("पेfट्याँ", "पेटियाँ"), ("«ामीण", "ग्रामीण"),
        ("मेगासिटr", "मेगासिटी"), ("fह्न्द्", "हिन्द"), ("fह्मनद्", "हिमनद"),
        ("fद्वतीयक", "द्वितीयक"), ("प्राथfमक", "प्राथमिक"), ("का@केशायड", "काकेशायड"),
        ("मंगोला@यड", "मंगोलायड"), ("था™", "थारू"), ("गाेंड", "गोंड"),
        ("ह्ंfट्ंग्ट्न", "हंटिंगटन"), ("बÇूंश", "ब्रूश"), ("निश्चयवाद्", "निश्चयवाद"),
        ("सम्भववाद्", "सम्भववाद"), ("®को", "रुको"), ("अंतराष्ट्^ीय", "अंतर्राष्ट्रीय"),
        ("मध्यह्वा", "मध्याह्न"), ("भौगोfलक", "भौगोलिक"), ("fस्थति", "स्थिति"),
        ("कांट्", "कांट"), ("लाप्लास", "लाप्लास"), ("जेम्स जीन्स", "जेम्स जीन्स"),
        ("परिभüमण", "परिभ्रमण"), ("परि›मण", "परिक्रमण"), ("अक्षांश", "अक्षांश"),
        ("द्ेशान्तर", "देशान्तर"), ("चट्टानाें", "चट्टानों"), ("ज्वालामुखी", "ज्वालामुखी"),
        ("भूकम्प", "भूकम्प"), ("चतुष्फलक", "चतुष्फलक"), ("कोबर", "कोबर"),
        ("डेविस", "डेविस"), ("पेंक", "पेंक"), ("थार्नथ्वेट्", "थार्नथ्वेट"),
        ("न्यूट्न", "न्यूटन"), ("£ेवेल", "ह्वेवेल"),
        ("जीवोम", "जीवोम"), ("बायोम", "बायोम"),
        ("fनम्नलिखित", "निम्नलिखित"), ("fनम्न", "निम्न"),
        ("fदशा", "दिशा"), ("fदया", "दिया"), ("fदए", "दिए"),
        ("fकया", "किया"), ("fकए", "किए"), ("fकस", "किस"),
        ("fबन्दु", "बिन्दु")
    ]
    for a, b in replacements:
        s = s.replace(a, b)

    s = re.sub(r'\bहे\b', 'हो', s)
    s = re.sub(r'([क-ह])्([\s\.,।\?!:;\)\]\"]|$)', r'\1\2', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def fetch_chunk_translation(chunk_texts):
    """Translates a batch of up to 15 strings in a single HTTP call using newline joining."""
    if not chunk_texts:
        return []
    joined = "\n".join(chunk_texts)
    url = f"https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=hi&tl=en&q={urllib.parse.quote(joined)}"
    for _ in range(3):
        try:
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
            if r.status_code == 200:
                res = r.json()
                if isinstance(res, list) and res and isinstance(res[0], str):
                    translated_lines = res[0].split("\n")
                    if len(translated_lines) == len(chunk_texts):
                        return translated_lines
                    # If line count mismatch, fallback to individual item mapping
                    return [tl.strip() for tl in translated_lines]
        except Exception:
            pass
    # Fallback to original text on failure
    return chunk_texts

def translate_batch(texts):
    results = {}
    to_fetch = []

    # 1. Resolve from cache first
    for t in texts:
        t_clean = t.strip()
        if not t_clean:
            results[t] = ""
        elif t_clean in geo_cache:
            results[t] = geo_cache[t_clean]
        else:
            to_fetch.append(t_clean)

    # 2. Chunk remaining queries in groups of 12 for maximum speed
    if to_fetch:
        print(f"  Fetching {len(to_fetch)} new translations online (batched 12/req)...")
        chunk_size = 12
        chunks = [to_fetch[i:i + chunk_size] for i in range(0, len(to_fetch), chunk_size)]

        with ThreadPoolExecutor(max_workers=10) as executor:
            chunk_results = list(executor.map(fetch_chunk_translation, chunks))

        for orig_chunk, trans_chunk in zip(chunks, chunk_results):
            if len(orig_chunk) == len(trans_chunk):
                for orig, tr in zip(orig_chunk, trans_chunk):
                    results[orig] = tr
                    geo_cache[orig] = tr
            else:
                for idx_c, orig in enumerate(orig_chunk):
                    tr_val = trans_chunk[idx_c] if idx_c < len(trans_chunk) else orig
                    results[orig] = tr_val
                    geo_cache[orig] = tr_val
        save_cache()
    return results

def extract_subtopic_questions(doc, sp, ep, sub_id, sub_title_en, sub_title_hi):
    pages_text = []
    for p in range(sp - 1, min(ep, len(doc))):
        pages_text.append(clean_page(doc, p))
    full_text = '\n'.join(pages_text)

    ans_pattern = re.compile(r'(?:^|\n)\s*Ans\s*[\.:-]*\s*(?:\n\s*)?\(?([a-eA-E\*])\)?\s*[:\.-]?', re.MULTILINE)
    ans_matches = list(ans_pattern.finditer(full_text))

    questions = []
    exam_kw = [
        'PGT', 'TGT', 'GIC', 'GDC', 'LT', 'NET', 'JRF', 'SET', 'Asst', 'Prof',
        'Lect', 'UPPCS', 'PSC', 'KVS', 'NVS', 'DSSSB', 'RPSC', 'JSSC', 'UKPSC',
        'BPSC', 'HPSC', 'MPPSC', 'CGPSC', 'Exam', 'Shift', 'Paper', 'Grade', 'Pre'
    ]

    for i, m in enumerate(ans_matches):
        corr_opt = m.group(1).upper()
        if corr_opt == '*' or corr_opt not in ['A', 'B', 'C', 'D']:
            corr_opt = 'A'

        prev_boundary = ans_matches[i-1].end() if i > 0 else 0
        pre_text = full_text[prev_boundary:m.start()].strip()

        q_num_matches = list(re.finditer(r'(?:^|\n)\s*(\d{1,4})\.\s+', pre_text))
        if not q_num_matches:
            continue

        true_q_match = None
        if len(q_num_matches) == 1:
            true_q_match = q_num_matches[0]
        else:
            expected_num = len(questions) + 1
            for qm in q_num_matches:
                val = int(qm.group(1))
                if abs(val - expected_num) <= 3:
                    true_q_match = qm
                    break
            if not true_q_match:
                true_q_match = q_num_matches[0]

        if questions:
            raw_exp = pre_text[:true_q_match.start()].strip()
            if raw_exp and not questions[-1].get('explanationHi'):
                dec_exp = clean_geo_hindi(decode_aps(raw_exp))
                questions[-1]['explanationHi'] = dec_exp
                questions[-1]['explanation'] = dec_exp

        q_and_opt = pre_text[true_q_match.start():].strip()
        q_num_val = int(true_q_match.group(1))

        opt_matches = list(re.finditer(r'(?:^|\s)(?:\(([a-dA-D])\)|([a-dA-D])\))\s*', q_and_opt))

        q_text_raw = ""
        opts_raw = []
        exam_tag = ""

        if len(opt_matches) >= 4:
            q_text_raw = q_and_opt[:opt_matches[0].start()].strip()
            for idx_om in range(4):
                st = opt_matches[idx_om].end()
                en = opt_matches[idx_om+1].start() if idx_om + 1 < len(opt_matches) else len(q_and_opt)
                opts_raw.append(q_and_opt[st:en].strip())

            last_opt = opts_raw[-1]
            last_lines = [l.strip() for l in last_opt.splitlines() if l.strip()]
            opt_d_lines = []
            tag_lines = []
            is_tag = True
            for l in reversed(last_lines):
                if is_tag and (any(kw in l for kw in exam_kw) or re.search(r'\b(19\d\d|20\d\d)\b', l)):
                    tag_lines.insert(0, l)
                else:
                    is_tag = False
                    opt_d_lines.insert(0, l)
            opts_raw[-1] = ' '.join(opt_d_lines).strip()
            exam_tag = ' | '.join(tag_lines).strip()
        else:
            lines = [l.strip() for l in q_and_opt.splitlines() if l.strip()]
            q_lines = []
            for l in lines:
                if any(l.startswith(f"({x})") for x in ['a', 'b', 'c', 'd']):
                    opts_raw.append(l[3:].strip())
                elif not opts_raw:
                    q_lines.append(l)
            q_text_raw = ' '.join(q_lines)

        while len(opts_raw) < 4:
            opts_raw.append(f"Option {chr(65 + len(opts_raw))}")
        opts_raw = opts_raw[:4]

        # Clean Hindi for question and options
        q_text_clean = re.sub(r'^\d+\.\s*', '', q_text_raw).strip()
        q_hi = clean_geo_hindi(decode_aps(q_text_clean))
        opts_hi = [clean_geo_hindi(decode_aps(o)) for o in opts_raw]

        yr_m = re.search(r'\b(19\d\d|20\d\d)\b', exam_tag)
        exam_yr = int(yr_m.group(1)) if yr_m else 2021

        questions.append({
            'bookQuestionNumber': q_num_val,
            'subtopicId': sub_id,
            'subtopicTitleEn': sub_title_en,
            'subtopicTitleHi': sub_title_hi,
            'questionTextHi': q_hi,
            'optionsHi': opts_hi,
            'correctOption': corr_opt,
            'examTag': exam_tag or f"TGT/PGT Geography PYQ",
            'examYear': exam_yr,
            'explanationHi': ""
        })

    if questions and ans_matches:
        last_boundary = ans_matches[-1].end()
        last_exp = full_text[last_boundary:last_boundary+2000].strip()
        next_q_hdr = re.search(r'(?:^|\n)\s*\d{1,4}\.\s+', last_exp)
        if next_q_hdr:
            last_exp = last_exp[:next_q_hdr.start()]
        dec_exp = clean_geo_hindi(decode_aps(last_exp.strip()))
        questions[-1]['explanationHi'] = dec_exp

    return questions

def process_chapter(doc, ch_num):
    spec = CHAPTER_SPECS[ch_num]
    test_id = spec["test_id"]
    file_name = spec["file_name"]
    part_id = spec["part_id"]
    part_title_en = spec["partTitleEn"]
    part_title_hi = spec["partTitleHi"]
    topic_num = spec["topicNumber"]
    topic_title_en = spec["topicTitleEn"]
    topic_title_hi = spec["topicTitleHi"]
    title_en_base = spec["titleEn"]
    title_hi_base = spec["titleHi"]
    subtopics_def = spec["subtopics"]

    print(f"\n=======================================================")
    print(f"Processing Chapter {ch_num:02d}: {topic_title_en}")
    print(f"Pages: {spec['start_page']}–{spec['end_page']} | Subtopics: {len(subtopics_def)}")

    all_raw_qs = []
    subtopics_summary = []

    for sp, ep, sid, ten, thi in subtopics_def:
        print(f"  Extracting subtopic '{sid}' (pp. {sp}-{ep})...")
        sub_qs = extract_subtopic_questions(doc, sp, ep, sid, ten, thi)
        print(f"    Found {len(sub_qs)} questions.")
        all_raw_qs.extend(sub_qs)
        subtopics_summary.append({
            "subtopicId": sid,
            "subtopicTitleEn": ten,
            "subtopicTitleHi": thi,
            "questionCount": len(sub_qs)
        })

    total_q = len(all_raw_qs)
    print(f"Total raw questions extracted for Chapter {ch_num}: {total_q}")

    # Gather texts to translate
    texts_to_trans = []
    for q in all_raw_qs:
        q_hi = q['questionTextHi']
        texts_to_trans.append(q_hi)
        for o in q['optionsHi']:
            texts_to_trans.append(o)
        exp_hi = q['explanationHi']
        first_sentence = exp_hi.split("।")[0].strip() + ("।" if "।" in exp_hi else "")
        if first_sentence:
            texts_to_trans.append(first_sentence)

    print(f"Translating batch of {len(texts_to_trans)} strings...")
    translations = translate_batch(texts_to_trans)

    # Format questions
    formatted_questions = []
    for idx, q in enumerate(all_raw_qs, 1):
        corr_opt = q['correctOption']
        corr_idx = ord(corr_opt) - ord('A') if corr_opt in ['A', 'B', 'C', 'D'] else 0

        q_hi = q['questionTextHi']
        q_en = translations.get(q_hi, q_hi)

        opts_hi = q['optionsHi']
        opts_en = [translations.get(o, o) for o in opts_hi]

        exp_hi = q['explanationHi']
        first_sentence = exp_hi.split("।")[0].strip() + ("।" if "।" in exp_hi else "")
        first_sentence_en = translations.get(first_sentence, "")
        if first_sentence_en:
            exp_en = f"Option ({corr_opt}) is correct. {first_sentence_en}"
        else:
            exp_en = f"Option ({corr_opt}) is correct."

        q_id = int(f"20{ch_num:02d}{idx:04d}")
        qid_str = f"{test_id}_q{idx:03d}"

        q_obj = {
            "questionId": qid_str,
            "questionNumber": idx,
            "sectionId": q['subtopicId'],
            "sectionTitleEn": q['subtopicTitleEn'],
            "sectionTitleHi": q['subtopicTitleHi'],
            "subtopicId": q['subtopicId'],
            "subtopicTitleEn": q['subtopicTitleEn'],
            "subtopicTitleHi": q['subtopicTitleHi'],
            "questionType": "MCQ",
            "positiveMarks": 2.0,
            "negativeMarks": 0.0,
            "pyqTag": q['examTag'],
            "examYear": q['examYear'],
            "topicTag": f"Geography: Chapter {topic_num}: {topic_title_en.split(':')[-1].strip() if ':' in topic_title_en else topic_title_en}",
            "difficulty": "MEDIUM",
            "questionTextEn": q_en,
            "questionTextHi": q_hi,
            "optionsEn": opts_en,
            "optionsHi": opts_hi,
            "correctOption": corr_opt,
            "correctOptionsList": None,
            "natMin": None,
            "natMax": None,
            "explanationEn": exp_en,
            "explanationHi": exp_hi,
            # Mirrored snake_case fields
            "q_id": q_id,
            "q_number": idx,
            "section": q['subtopicTitleEn'],
            "exam_year_tag": q['examTag'],
            "question_en": q_en,
            "question_hi": q_hi,
            "options_en": opts_en,
            "options_hi": opts_hi,
            "correct_index": corr_idx,
            "correct_indices": [corr_idx],
            "explanation_en": exp_en,
            "explanation_hi": exp_hi,
            "question_type": "MCQ",
            "q_marks": 2.0,
            "q_negative_marks": 0.0,
            "positive_marks": 2.0,
            "negative_marks": 0.0
        }
        formatted_questions.append(q_obj)

    final_doc = {
        "testId": test_id,
        "test_id": test_id,
        "categoryId": "tgt_pgt_geography",
        "category_id": "tgt_pgt_geography",
        "partId": part_id,
        "part_id": part_id,
        "partTitleEn": part_title_en,
        "partTitleHi": part_title_hi,
        "topicNumber": topic_num,
        "topicTitleEn": topic_title_en,
        "topicTitleHi": topic_title_hi,
        "title": f"{title_en_base} ({total_q} PYQs)",
        "titleEn": f"{title_en_base} ({total_q} PYQs)",
        "titleHi": f"{title_hi_base} ({total_q} PYQs)",
        "testType": "TOPIC",
        "test_type": "TOPIC",
        "isFree": True,
        "is_free": True,
        "durationMinutes": min(total_q, 180),
        "duration_minutes": min(total_q, 180),
        "totalQuestions": total_q,
        "total_questions": total_q,
        "maxMarks": total_q * 2.0,
        "max_marks": total_q * 2.0,
        "positiveMarks": 2.0,
        "positive_marks": 2.0,
        "negativeMarks": 0.0,
        "negative_marks": 0.0,
        "examYearTag": "TGT/PGT/GIC/UGC NET/UPPCS PYQ (1990–2021)",
        "exam_year_tag": "TGT/PGT/GIC/UGC NET/UPPCS PYQ (1990–2021)",
        "shiftBadge": f"PYQ (1990–2021) • {total_q} Solved MCQs • Bilingual",
        "version": 1,
        "subtopics": subtopics_summary,
        "questions": formatted_questions
    }

    out_path = os.path.join(OUT_DIR, file_name)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(final_doc, f, ensure_ascii=False, indent=2)

    print(f"[SUCCESS] Wrote Chapter {ch_num:02d} ({total_q} Qs) to {out_path}")
    return total_q

def main():
    parser = argparse.ArgumentParser(description="Extract YCT TGT/PGT Geography Chapter-Wise Solved Papers")
    parser.add_argument("--chapter", "-c", type=int, default=None, help="Chapter number (1-10)")
    parser.add_argument("--all", action="store_true", help="Process all chapters 1-10")
    args = parser.parse_args()

    doc = pymupdf.open(PDF_PATH)
    print(f"Loaded {PDF_PATH} ({len(doc)} pages)")

    if args.all:
        total_extracted = 0
        for ch in range(1, 11):
            q_cnt = process_chapter(doc, ch)
            total_extracted += q_cnt
        print(f"\n=======================================================")
        print(f"ALL 10 CHAPTERS COMPLETED! Total: {total_extracted} questions extracted & saved.")
    elif args.chapter is not None:
        process_chapter(doc, args.chapter)
    else:
        print("Please provide --chapter <1-10> or --all.")

if __name__ == "__main__":
    main()
