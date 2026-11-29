import pymupdf
import re
import sys
sys.path.insert(0, 'scripts')
from parse_tgt_pgt_geography import clean_page

doc = pymupdf.open(r"C:\Users\yedde\Downloads\GEOGRAPHY CHAPTER-WISE SOLVED PAPERS.pdf")

CHAPTERS = [
    (1, "tgt_pgt_geo_ch01_meaning_scope", 9, 14, [
        (9, 14, "sub_01_meaning_scope", "(i) Definition, Nature, Dualism & Geographical Thought", "(i) परिभाषा, प्रकृति, द्वैतवाद एवं भौगोलिक चिंतन")
    ]),
    (2, "tgt_pgt_geo_ch02_physical_geography", 15, 70, [
        (15, 21, "sub_01_solar_system", "(i) Solar System — Introduction", "(i) सौर मण्डल — परिचय"),
        (22, 27, "sub_02_origin_of_earth", "(ii) Origin of the Earth (Kant, Laplace, Jeans)", "(ii) पृथ्वी की उत्पत्ति (कांट, लाप्लास, जेम्स जीन्स)"),
        (28, 30, "sub_03_earth_motions", "(iii) Rotation, Revolution & Inclination of Earth", "(iii) पृथ्वी का परिभ्रमण, परिक्रमण एवं झुकाव"),
        (31, 31, "sub_04_eclipses", "(iv) Solar and Lunar Eclipses", "(iv) सूर्य ग्रहण और चन्द्र ग्रहण"),
        (32, 35, "sub_05_latitude_longitude", "(v) Latitude and Longitude", "(v) अक्षांश एवं देशान्तर"),
        (36, 70, "sub_06_gis_gps_time", "(vi) GIS, GPS, Prime Meridian, IDL & Time", "(vi) भौगोलिक सूचना प्रणाली, जी.पी.एस., प्रधान मध्याह्न व समय"),
    ]),
    (3, "tgt_pgt_geo_ch03_lithosphere", 71, 176, [
        (71, 77, "sub_01_interior_earth", "(i) Internal Structure of the Earth (SIAL, SIMA, NIFE)", "(i) पृथ्वी की आंतरिक संरचना (सियाल, सीमा, निफे)"),
        (78, 88, "sub_02_rocks", "(ii) Types and Characteristics of Rocks", "(ii) चट्टानों के प्रकार एवं विशेषताएँ"),
        (89, 95, "sub_03_volcanism", "(iii) Volcanism, Volcanoes & World Distribution", "(iii) ज्वालामुखी क्रिया एवं विश्व वितरण"),
        (96, 101, "sub_04_earthquakes", "(iv) Earthquakes: Origin & Distribution", "(iv) भूकम्प: उत्पत्ति एवं विवरण"),
        (102, 107, "sub_05_continents_oceans", "(v) Distribution of Continents & Oceans (Tetrahedral Theory)", "(v) महाद्वीपों एवं महासागरों का वितरण"),
        (108, 123, "sub_06_mountains_plate_tectonics", "(vi) Mountain Building, Kober & Plate Tectonics", "(vi) पर्वत निर्माण, कोबर व प्लेट विवर्तनिकी सिद्धांत"),
        (124, 126, "sub_07_plateaus_plains", "(vii) Plateaus & Plains: Origin & Classification", "(vii) पठार एवं मैदान: उत्पत्ति एवं वर्गीकरण"),
        (127, 139, "sub_08_weathering_erosion_davis", "(viii) Weathering, Erosion & Davis Cycle of Erosion", "(viii) अपक्षय, अपरदन एवं डेविस का अपरदन चक्र"),
        (140, 176, "sub_09_landforms", "(ix) Fluvial, Aeolian & Glacial Landforms", "(ix) नदी, वायु एवं हिमनद द्वारा उत्पन्न स्थलाकृतियाँ"),
    ]),
    (4, "tgt_pgt_geo_ch04_atmosphere", 177, 269, [
        (177, 197, "sub_01_composition_structure", "(i) Composition & Structure of Atmosphere", "(i) वायुमण्डल का संघटन एवं संरचना"),
        (198, 217, "sub_02_insolation_temperature", "(ii) Insolation & Temperature Distribution", "(ii) सूर्यातप एवं तापमान का वितरण"),
        (218, 242, "sub_03_pressure_winds", "(iii) Atmospheric Pressure, Belts & Planetary Winds", "(iii) वायुदाब, पेटियाँ एवं ग्रहीय पवनें"),
        (243, 246, "sub_04_monsoon", "(iv) Monsoon: Origin & Distribution", "(iv) मानसून: उत्पत्ति एवं वितरण"),
        (247, 258, "sub_05_precipitation", "(v) Forms of Condensation & Types of Rainfall", "(v) वर्षण के स्वरूप एवं वर्षा के प्रकार"),
        (259, 269, "sub_06_climatic_regions", "(vi) World Climatic Regions (Koppen, Thornthwaite, Trewartha)", "(vi) विश्व के जलवायविक प्रदेश"),
    ]),
    (5, "tgt_pgt_geo_ch05_hydrosphere", 270, 325, [
        (270, 290, "sub_01_ocean_bottom_relief", "(i) Relief of the Ocean Floor", "(i) महासागरीय नितल का उच्चावच"),
        (291, 302, "sub_02_temperature_salinity", "(ii) Temperature & Salinity of Ocean Water", "(ii) महासागरीय जल का तापमान एवं लवणता"),
        (303, 319, "sub_03_ocean_currents", "(iii) Ocean Currents: Origin & Effects", "(iii) महासागरीय जलधाराएँ: उत्पत्ति एवं प्रभाव"),
        (320, 325, "sub_04_tides", "(iv) Tides: Types & Theories (Newton, Whewell)", "(iv) ज्वार-भाटा: प्रकार एवं सिद्धांत"),
    ]),
    (6, "tgt_pgt_geo_ch06_biosphere", 326, 367, [
        (326, 330, "sub_01_biosphere_concept", "(i) Biosphere: Meaning & Concept", "(i) जैवमण्डल: अर्थ एवं संकल्पना"),
        (331, 346, "sub_02_ecosystem", "(ii) Ecosystem & Biosphere as an Ecosystem", "(ii) पारिस्थितिकी तंत्र"),
        (347, 352, "sub_03_ecological_succession", "(iii) Ecological Succession (Primary & Secondary)", "(iii) जैव अनुक्रम (प्राथमिक एवं द्वितीयक)"),
        (353, 367, "sub_04_world_biomes", "(iv) Major Biomes of the World", "(iv) विश्व के प्रमुख जीवोम (बायोम)"),
    ]),
    (7, "tgt_pgt_geo_ch07_human_settlement_geography", 368, 497, [
        (368, 418, "sub_01_human_geo_concepts", "(i) Meaning, Scope, Determinism, Possibilism & Neo-Determinism", "(i) अर्थ, विषय क्षेत्र, निश्चयवाद, सम्भववाद व नव-निश्चयवाद"),
        (419, 442, "sub_02_population_demographic", "(ii) Population Growth & Demographic Transition", "(ii) जनसंख्या वृद्धि एवं जनांकिकीय संक्रमण"),
        (443, 467, "sub_03_human_races_tribes", "(iii) Human Races & World Tribes", "(iii) मानव प्रजातियाँ एवं प्रमुख जनजातियाँ"),
        (468, 497, "sub_04_settlements_urbanization", "(iv) Rural & Urban Settlements, Urbanization & Megacities", "(iv) ग्रामीण व नगरीय अधिवास, नगरीकरण एवं मेगासिटी"),
    ]),
    (8, "tgt_pgt_geo_ch08_economic_geography", 498, 606, [
        (498, 522, "sub_01_economic_theories_sectors", "(i) Meaning, Scope, Theories & Economic Activities (Primary–Quaternary)", "(i) अर्थ, सिद्धांत एवं आर्थिक क्रियाएँ"),
        (523, 550, "sub_02_world_agriculture", "(ii) World Crops: Rice, Wheat, Sugarcane, Tea, Coffee, Rubber", "(ii) प्रमुख फसलें: उत्पादन एवं विश्व वितरण"),
        (551, 571, "sub_03_energy_minerals", "(iii) Energy & Mineral Resources (Coal, Petroleum, Iron Ore)", "(iii) ऊर्जा एवं खनिज संसाधन"),
        (572, 606, "sub_04_industries_trade_ports", "(iv) Industrial Location, Regions, Trade Routes & Ports", "(iv) उद्योग, औद्योगिक प्रदेश, व्यापार मार्ग एवं पत्तन"),
    ]),
    (9, "tgt_pgt_geo_ch09_indian_geography", 607, 835, [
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
        (817, 835, "sub_11_urbanization_transport_trade", "(xi) Urbanization, Transport (Rail/Road), Foreign Trade & Ports", "(xi) नगरीकरण, परिवहन, विदेशी व्यापार एवं प्रमुख पत्तन"),
    ]),
    (10, "tgt_pgt_geo_ch10_miscellaneous", 836, 864, [
        (836, 864, "sub_01_miscellaneous_cartography", "(i) Miscellaneous Geography & Cartography PYQs", "(i) विविध भूगोल एवं मानचित्रकला")
    ])
]

total_all = 0
for ch_idx, file_id, ch_sp, ch_ep, subs in CHAPTERS:
    ch_total = 0
    sub_counts = []
    for sp, ep, sid, ten, thi in subs:
        txt = "\n".join([clean_page(doc, p-1) for p in range(sp, ep+1)])
        ans_m = list(re.finditer(r'(?:^|\n)\s*Ans\s*[\.:-]*\s*\(?([a-eA-E\*])\)?', txt))
        sub_counts.append(f"{sid}: {len(ans_m)}")
        ch_total += len(ans_m)
    total_all += ch_total
    print(f"Ch {ch_idx:02d} ({file_id}, pp. {ch_sp}-{ch_ep}): Total {ch_total} Qs | {', '.join(sub_counts[:3])}...")
print(f"\nGRAND TOTAL ACROSS ALL 10 CHAPTERS: {total_all} Qs")
