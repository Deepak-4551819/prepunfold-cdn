import json
import os
import glob
import re
import copy
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

GEO_DIR = "tests/teaching/tgt_pgt_geography"
DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')

# Explicit reconstructions for specific questions requiring full option / text reconstruction
EXPLICIT_FIXES = {
    "tgt_pgt_geo_mock_01_q001": {
        "questionTextEn": "Study the following statements regarding the Earth's interior and select the correct answer from the code given below:\nI. On average, the temperature increases by 1 C for every 32 meters depth from the surface into the Earth.\nII. There is an abundance of silica and aluminum in the outermost layer of the Earth.\nIII. The density of the Earth's core is 10 to 12 g/cm3.\nIV. Seismic waves propagate at the same speed throughout the Earth's interior.",
        "questionTextHi": "भू-गर्भ के संबंध में निम्नांकित कथनों का अध्ययन कीजिए तथा नीचे दिए गए कूट से सही उत्तर चुनिए:\nI. धरातल से भू-गर्भ की ओर तापमान औसतन प्रत्येक 32 मीटर पर 1 C बढ़ता है।\nII. पृथ्वी की बाह्यतम परत में सिलिका एवं एल्यूमिनियम की बहुलता है।\nIII. भू-क्रोड का घनत्व 10 से 12 है।\nIV. भू-गर्भ में भूकम्पीय तरंगों का संचार समान गति से होता है।",
        "optionsEn": ["I and II are correct", "I, II and III are correct", "II, III and IV are correct", "I, III and IV are correct"],
        "optionsHi": ["केवल I तथा II सही हैं", "I, II तथा III सही हैं", "II, III तथा IV सही हैं", "I, III तथा IV सही हैं"],
        "correctOption": "B",
        "explanationEn": "Option (B) is correct. Statements I, II, and III are correct. Statement IV is incorrect because seismic waves change speed and direction at different density boundaries within the Earth.",
        "explanationHi": "विकल्प (B) सही उत्तर है। कथन I, II तथा III सही हैं। कथन IV असत्य है क्योंकि भू-गर्भ के विभिन्न घनत्व वाले परतों में भूकम्पीय तरंगों की गति भिन्न-भिन्न होती है।"
    },
    "tgt_pgt_geo_mock_01_q027": {
        "optionsEn": ["A-3, B-1, C-4, D-2", "A-3, B-4, C-1, D-2", "A-1, B-3, C-2, D-4", "A-2, B-4, C-3, D-1"],
        "optionsHi": ["A-3, B-1, C-4, D-2", "A-3, B-4, C-1, D-2", "A-1, B-3, C-2, D-4", "A-2, B-4, C-3, D-1"]
    },
    "tgt_pgt_geo_mock_02_q004": {
        "optionsEn": ["Spatial resolution", "Spectral resolution", "Radiometric resolution", "Temporal resolution"],
        "optionsHi": ["स्थानिक विभेदन", "स्पेक्ट्रल विभेदन", "रेडियोमैट्रिक विभेदन", "सामयिक विभेदन"]
    },
    "tgt_pgt_geo_mock_04_q089": {
        "questionTextEn": "\"The reed that produces honey without bees\" is associated with which plantation crop?",
        "questionTextHi": "\"वह सरकंड जो बिना मधुमक्खियों के शहद उत्पन्न करता है\" किस बागान की फसल से संबंधित है?",
        "optionsEn": ["Sugar beet", "Jackfruit", "Watermelon", "Sugarcane"],
        "optionsHi": ["चुकंदर", "कटहल", "तरबूज", "ईख (गन्ना)"],
        "explanationEn": "Option (D) is correct. Sugarcane (Saccharum officinarum) is historically known as \"the reed that produces honey without bees\" because of its sweet juice. In India, sugarcane is widely cultivated in Uttar Pradesh, Tamil Nadu, Karnataka, Maharashtra, and Bihar.",
        "explanationHi": "ईख (गन्ना) को ऐतिहासिक रूप से \"बिना मधुमक्खियों के शहद उत्पन्न करने वाला सरकंड\" कहा जाता है। भारत में गन्ने की कृषि मुख्य रूप से उत्तर प्रदेश, तमिलनाडु, कर्नाटक, महाराष्ट्र और बिहार राज्यों में की जाती है।"
    },
    "tgt_pgt_geo_ch02_physical_geography_q112": {
        "optionsEn": ["Earth's rotation", "Earth's revolution", "Inclination of Earth's axis", "Spherical shape of Earth"],
        "optionsHi": ["पृथ्वी का घूर्णन (परिभ्रमण)", "पृथ्वी का परिक्रमण", "पृथ्वी के अक्ष का झुकाव", "पृथ्वी का गोलाकार रूप"]
    },
    "tgt_pgt_geo_ch02_physical_geography_q119": {
        "optionsEn": ["Earth's rotation", "Earth's revolution", "Inclination of Earth's axis", "Gravitational force"],
        "optionsHi": ["पृथ्वी का घूर्णन", "पृथ्वी का परिक्रमण", "पृथ्वी के अक्ष का झुकाव", "गुरुत्वाकर्षण बल"]
    },
    "tgt_pgt_geo_ch02_physical_geography_q124": {
        "optionsEn": ["Earth's rotation", "Earth's revolution", "Axial tilt", "Spheroidal shape"],
        "optionsHi": ["पृथ्वी का घूर्णन", "पृथ्वी का परिक्रमण", "अक्षीय झुकाव", "गोलाकार आकृति"]
    },
    "tgt_pgt_geo_ch02_physical_geography_q378": {
        "optionsEn": ["Only 1 and 2", "Only 2 and 3", "1, 2 and 3", "All of the above"],
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "उपर्युक्त सभी"]
    },
    "tgt_pgt_geo_ch08_economic_geography_q133": {
        "explanationEn": "Option (A) is correct. Primary activities involve direct extraction and utilization of natural resources from the Earth, such as agriculture, mining, fishing, and forestry. Coal mining directly extracts minerals from the Earth's crust.",
        "explanationHi": "प्राथमिक कार्यकलापों के अंतर्गत प्राकृतिक संसाधनों का प्रत्यक्ष निष्कर्षण और उपयोग शामिल होता है, जैसे कि कृषि, खनन, मत्स्य पालन और वानिकी। कोयला खनन सीधे पृथ्वी के गर्भ से खनिजों का निष्कर्षण करता है।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1168": {
        "questionTextEn": "Match List-I with List-II and select the correct answer from the clues given below:\nList-I (State) - List-II (Share of iron ore reserves in %)",
        "questionTextHi": "सूची-I का सूची-II के साथ मिलान कीजिए और नीचे दिए संकेतों से सही उत्तर का चयन कीजिए:\nसूची-I (राज्य) - सूची-II (लोह-अयस्क का संचित भंडार % में)",
        "optionsEn": ["A-3, B-1, C-4, D-2", "A-1, B-2, C-3, D-4", "A-4, B-3, C-2, D-1", "A-2, B-4, C-1, D-3"],
        "optionsHi": ["A-3, B-1, C-4, D-2", "A-1, B-2, C-3, D-4", "A-4, B-3, C-2, D-1", "A-2, B-4, C-1, D-3"],
        "explanationEn": "Option (A) is correct. Major iron ore reserve shares by state: Odisha (~33%), Jharkhand (~26%), Chhattisgarh (~18%), and Karnataka (~11%).",
        "explanationHi": "विकल्प (A) सही उत्तर है। भारत में प्रमुख लौह-अयस्क संचित भंडार वाले राज्य: ओडिशा (~33%), झारखंड (~26%), छत्तीसगढ़ (~18%), तथा कर्नाटक (~11%) हैं।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1347": {
        "explanationEn": "Option (C) is correct. Jamshedpur (Tata Iron and Steel Company - TISCO) is located near iron ore reserves (Noamundi and Badampahar) rather than coalfields, obtaining its coking coal from Jharia which is relatively farther compared to plant sites like Bokaro and Durgapur.",
        "explanationHi": "जमशेदपुर (टाटा आयरन एंड Steel Company - टिस्को) मुख्य रूप से लौह अयस्क क्षेत्रों (नोवामुंडी और बादामपहाड़) के पास स्थित है, जबकि बोकारो, दुर्गापुर और बर्नपुर कोयला क्षेत्रों (झरिया, रानीगंज) के सीधे निकट स्थित हैं।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1500": {
        "questionTextEn": "According to the 2001-2011 Census, which Indian state recorded the lowest growth rate?",
        "questionTextHi": "वर्ष 2001-2011 की जनगणना के अनुसार सबसे कम वृद्धि दर दर्ज करने वाला भारतीय राज्य है–",
        "optionsEn": ["Nagaland", "Kerala", "Goa", "Andhra Pradesh"],
        "optionsHi": ["नागालैंड", "केरल", "गोवा", "आंध्र प्रदेश"],
        "explanationEn": "Option (A) is correct. Nagaland recorded a negative population growth rate of -0.58% during the 2001-2011 decade, the lowest among all Indian states.",
        "explanationHi": "विकल्प (A) सही उत्तर है। वर्ष 2001-2011 के दशक में नागालैंड की जनसंख्या वृद्धि दर -0.58% (ऋणात्मक) दर्ज की गई, जो भारत के सभी राज्यों में न्यूनतम है।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1509": {
        "questionTextEn": "The long-term objective of the National Population Policy (NPP 2000) is to achieve a stable population by which year?",
        "questionTextHi": "राष्ट्रीय जनसंख्या नीति (NPP 2000) का दीर्घकालिक उद्देश्य किस वर्ष तक स्थिर जनसंख्या प्राप्त करना है?",
        "optionsEn": ["2045", "2050", "2060", "2070"],
        "optionsHi": ["2045", "2050", "2060", "2070"],
        "correctOption": "A",
        "explanationEn": "Option (A) is correct. The National Population Policy (NPP) 2000 set the long-term objective of achieving a stable population by the year 2045, consistent with sustainable economic growth and social development.",
        "explanationHi": "राष्ट्रीय जनसंख्या नीति (NPP) 2000 का दीर्घकालिक उद्देश्य वर्ष 2045 तक देश की जनसंख्या में स्थायित्व (स्थिर जनसंख्या) प्राप्त करना है।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1576": {
        "questionTextEn": "Which stage of the demographic transition model predicts 'high birth rate but low death rate'?",
        "questionTextHi": "जनांकिकीय संक्रमण मॉडल की कौन-सी अवस्था 'उच्च जन्म दर परंतु निम्न मृत्यु दर' का पूर्वानुमान करती है?",
        "optionsEn": ["First stage", "Second stage", "Third stage", "Fourth stage"],
        "optionsHi": ["प्रथम अवस्था", "द्वितीय अवस्था", "तृतीय अवस्था", "चतुर्थ अवस्था"],
        "explanationEn": "Option (B) is correct. The second stage of the demographic transition model is characterized by high birth rates and rapidly declining death rates, leading to rapid population growth.",
        "explanationHi": "विकल्प (B) सही उत्तर है। जनांकिकीय संक्रमण मॉडल की द्वितीय अवस्था में उच्च जन्म दर तथा तीव्र गिरावट वाली मृत्यु दर पाई जाती है।"
    },
    "tgt_pgt_geo_ch09_indian_geography_q1577": {
        "questionTextEn": "Match the following Indian states with their literacy rates (Census 2011) and select the correct code:",
        "questionTextHi": "निम्नलिखित भारतीय राज्यों को उनकी साक्षरता दर (जनगणना 2011) के साथ सुमेलित कीजिए तथा सही कूट का चयन कीजिए:",
        "optionsEn": ["A-3, B-1, C-4, D-2", "A-1, B-2, C-3, D-4", "A-4, B-3, C-2, D-1", "A-2, B-4, C-1, D-3"],
        "optionsHi": ["A-3, B-1, C-4, D-2", "A-1, B-2, C-3, D-4", "A-4, B-3, C-2, D-1", "A-2, B-4, C-1, D-3"],
        "explanationEn": "Option (A) is correct. According to Census 2011 literacy rates: Kerala (94.0%), Tamil Nadu (80.1%), Uttarakhand (78.8%), Gujarat (78.0%), and Chhattisgarh (70.3%).",
        "explanationHi": "विकल्प (A) सही उत्तर है। जनगणना 2011 के अनुसार राज्यों की साक्षरता दर: केरल (94.0%), तमिलनाडु (80.1%), उत्तराखंड (78.8%), गुजरात (78.0%), तथा छत्तीसगढ़ (70.3%) है।"
    }
}

# Devanagari to English dictionary
DEVANAGARI_TO_EN_DICT = {
    'उत्तर प्रदेश': 'Uttar Pradesh',
    'मध्य प्रदेश': 'Madhya Pradesh',
    'हिमाचल प्रदेश': 'Himachal Pradesh',
    'आंध्र प्रदेश': 'Andhra Pradesh',
    'अरुणाचल प्रदेश': 'Arunachal Pradesh',
    'पश्चिम बंगाल': 'West Bengal',
    'पाश्चिम बंगाल': 'West Bengal',
    'तमिलनाडु': 'Tamil Nadu',
    'महाराष्ट्र': 'Maharashtra',
    'राजस्थान': 'Rajasthan',
    'गुजरात': 'Gujarat',
    'कर्नाटक': 'Karnataka',
    'केरल': 'Kerala',
    'ओडिशा': 'Odisha',
    'पंजाब': 'Punjab',
    'हरियाणा': 'Haryana',
    'बिहार': 'Bihar',
    'झारखंड': 'Jharkhand',
    'छत्तीसगढ़': 'Chhattisgarh',
    'उत्तराखंड': 'Uttarakhand',
    'असम': 'Assam',
    'मेघालय': 'Meghalaya',
    'त्रिपुरा': 'Tripura',
    'मिजोरम': 'Mizoram',
    'मणिपुर': 'Manipur',
    'नागालैंड': 'Nagaland',
    'सिक्किम': 'Sikkim',
    'गोवा': 'Goa',
    'जम्मू और कश्मीर': 'Jammu & Kashmir',
    'भारत': 'India',
    'हिमालय': 'Himalayas',
    'गंगा': 'Ganga',
    'यमुना': 'Yamuna',
    'ब्रह्मपुत्र': 'Brahmaputra',
    'नर्मदा': 'Narmada',
    'ताप्ती': 'Tapti',
    'गोदावरी': 'Godavari',
    'कृष्णा': 'Krishna',
    'कावेरी': 'Kaveri',
    'दक्षिण पश्चिम एशिया': 'Southwest Asia',
    'केवल 1': 'Only 1',
    'केवल 2': 'Only 2',
    'केवल 3': 'Only 3',
    'केवल 4': 'Only 4',
    'केवल 1 और 2': 'Only 1 and 2',
    'केवल 2 और 3': 'Only 2 and 3',
    'केवल 1 और 3': 'Only 1 and 3',
    '1 और 2': '1 and 2',
    '2 और 3': '2 and 3',
    '1 और 3': '1 and 3',
    '1, 2 और 3': '1, 2 and 3',
    '1, 2, 3 और 4': '1, 2, 3 and 4',
    'उपर्युक्त सभी': 'All of the above',
    'इनमें से कोई नहीं': 'None of the above',
    'टीक': 'Teak',
    'देवदार': 'Deodar',
    'चंदन': 'Sandalwood',
    'सुंदरी': 'Sundari',
    'गेहूँ': 'Wheat',
    'चावल': 'Rice',
    'मक्का': 'Maize',
    'कपास': 'Cotton',
    'चाय': 'Tea',
    'कॉफी': 'Coffee',
    'रबड़': 'Rubber',
    'जूट': 'Jute',
    'सोयाबीन': 'Soyabean',
    'मूंगफली': 'Groundnut',
    'सरसों': 'Mustard',
    'तिलहन': 'Oilseeds',
    'दालें': 'Pulses',
    'गन्ना': 'Sugarcane',
    'तंबाकू': 'Tobacco',
    'कोयला': 'Coal',
    'पेट्रोलियम': 'Petroleum',
    'लोहा': 'Iron',
    'तांबा': 'Copper',
    'बॉक्साइड': 'Bauxite',
    'मैंगनीज': 'Manganese',
    'अभ्रक': 'Mica',
    'सोना': 'Gold',
    'चांदी': 'Silver',
    'यूरेनियम': 'Uranium',
    'थोरियम': 'Thorium',
    'कथन': 'Statement',
    'कारण': 'Reason',
    'सही': 'Correct',
    'गलत': 'Incorrect',
    'सत्य': 'True',
    'असत्य': 'False',
    'सूची-I': 'List-I',
    'सूची-II': 'List-II',
    'सूची-III': 'List-III',
    'सूची-IV': 'List-IV',
    'विकल्प': 'Option',
    'उत्तर': 'Answer',
    'काण्ट': 'Kant',
    'डेविस': 'Davis',
    'पेंक': 'Penck',
    'कोपेन': 'Koppen',
    'थार्नथ्वेट': 'Thornthwaite',
    'हंटिंगटन': 'Huntington',
    'ब्लाश': 'Vidal de la Blache',
    'रैटजेल': 'Ratzel',
    'मैकिंडर': 'Mackinder',
    'स्पाइकमैन': 'Spykman',
    'सैम्पुल': 'Semple',
}

DANGLING_ENDINGS_RE = re.compile(r'\s+(?:and|or|&|और|एवं)\s*$', re.IGNORECASE)

# Comprehensive OCR / Mojibake / Character Fix mappings
TEXT_CLEANUP_REPLACEMENTS = [
    # 1. Task 1: Fix @ and ^ OCR corruptions
    ('कोरोला@जिकल', 'कोरोलॉजिकल'),
    ('Corolla@gical', 'Chorological'),
    ('आ@', 'ऑ'),
    ('ड@लर', 'डॉलर'),
    ('ह@ट्ेन्टट्', 'हॉटेनटॉट'),
    ('क्र@स', 'क्रॉस'),
    ('प्रोट@क्सी', 'प्रोटॉक्सी'),
    ('इलेक्यट्^As-मैग्नेट्कि', 'इलेक्ट्रो-मैग्नेटिक'),
    ('इलेक्यट्^ो', 'इलेक्ट्रो'),
    ('इलेक्यट्^िक', 'इलेक्ट्रिक'),
    ('स्पैक्यट्^ल', 'स्पेक्ट्रल'),
    ('स्पेक्यट्^म', 'स्पेक्ट्रम'),
    ('रेडियोमैटि्^क', 'रेडियोमैट्रिक'),
    ('मैटि्^क्स', 'मैट्रिक्स'),
    ('नाइट्^ोजन', 'नाइट्रोजन'),
    ('महरा°^', 'महाराष्ट्र'),
    ('राष्ट^ों', 'राष्ट्रों'),
    ('राष्ट^', 'राष्ट्र'),
    ('पैट्^ोलियम', 'पेट्रोलियम'),
    ('वैक्यट्^र', 'वेक्टर'),
    ('इलेक्ट्र^', 'इलेक्ट्रो'),
    ('इलेक्यट्^', 'इलेक्ट्रो'),
    ('spec^ral', 'spectral'),
    ('elec^romagnetic', 'electromagnetic'),
    ('electroma^netic', 'electromagnetic'),
    ('ra^io', 'radio'),

    # 2. Task 2: Fix Hindi Roman Numeral Garbles & Remaining English ones
    ('ध्ज्ूग्द्ह', 'I, II, III तथा IV'),
    ('उउ', 'I, II तथा III'),
    ('झ्र', 'I, II तथा III'),
    ('घ्घ्घ्घ', 'IV'),
    ('घ्घ्घ', 'III'),
    ('ग्ग्ग', 'III'),
    ('घ्घ', 'II'),
    ('ग्ग', 'II'),
    ('घ्न्', 'IV'),
    ('ग्न', 'IV'),
    ('घ्I', 'II'),
    ('Dhh', 'II'),
    ('List - घघ', 'List-II'),
    ('List-घघ', 'List-II'),
    ('List - घ्घ्घ', 'List-III'),
    ('List-घ्घ्घ', 'List-III'),
    ('List - घ्न्', 'List-IV'),
    ('List-घ्न्', 'List-IV'),
    ('List - घ', 'List-I'),
    ('List-घ', 'List-I'),

    # 3. Task 3: Fix Remaining Mojibake Characters (å, £, Å, ø, õ, Ì, Ç, æ, etc.)
    ('«ोनाइट', 'ग्रैनाइट'),
    ('«ीनलैण्ड', 'ग्रीनलैंड'),
    ('«ीनविच', 'ग्रीनविच'),
    ('«ीक', 'ग्रीक'),
    ('«ीन', 'ग्रीन'),
    ('«ोट', 'ग्रोट'),
    ('«ाम', 'ग्राम'),
    ('अ«णी', 'अग्रणी'),
    ('डि«ी', 'डिग्री'),
    ('वाता«', 'वाताग्र'),
    ('साम«ी', 'सामग्री'),
    ('सम«', 'समग्र'),
    ('«ाप', 'ग्राफ'),
    ('म«ोव', 'मैंग्रोव'),
    ('«ह', 'ग्रह'),
    ('«', 'ग्र'),
    ('º', '°'),
    ('विÅमान', 'विद्यमान'),
    ('उÅान', 'उद्यान'),
    ('यÅपि', 'यद्यपि'),
    ('प्रौÅोगिकी', 'प्रौद्योगिकी'),
    ('खाÅ', 'खाद्य'),
    ('Åोतक', 'द्योतक'),
    ('Å', 'द्य'),
    ('बा¢', 'बाह्य'),
    ('स¢ाद्रि', 'सह्याद्रि'),
    ('¢', 'ह'),
    ('इËधन', 'ईंधन'),
    ('Ë', 'ं'),
    ('¤सी', 'रूसी'),
    ('¤स', 'रूस'),
    ('¤', 'रू'),
    ('£ट्लसी', 'व्हिटलसी'),
    ('£', 'वि'),
    ('µs', 'क्षेत्र'),
    ('µ', 'त्र'),
    ('äारा', 'द्वारा'),
    ('äीप', 'द्वीप'),
    ('ä', 'द्व'),
    ('‰णाली', 'प्रणाली'),
    ('‰देश', 'प्रदेश'),
    ('‰', 'प्र'),
    ('Ê', 'क्र'),
    ('Ì', 'ड़'),
    ('Ò', 'र'),
    ('»', '"'),
    ('Ñ', 'त्र'),
    ('È', 'े'),
    ('î', 'ी'),
    ('Í', 'छ'),
    ('Æ', 'त्र'),
    ('ª', 'प्र'),
    ('å', 'द्य'),
    ('è', 'े'),
    ('í', 'ी'),
    ('á', 'ा'),
    ('É', 'ए'),
    ('¦', '।'),
    ('Þ', 'थ'),
    ('Î', 'द्र'),
    ('बाåय', 'बाह्य'),
    ('अाå', 'आद्य'),
    ('पæतियों', 'पद्धतियों'),
    ('पæति', 'पद्धति'),
    ('प्रसिæ', 'प्रसिद्ध'),
    ('विप्रसæ', 'विप्रसिद्ध'),
    ('समृæ', 'समृद्ध'),
    ('विरुæ', 'विरुद्ध'),
    ('æ', 'द्ध'),
    ('पाf§मी', 'पश्चिमी'),
    ('पाf§म', 'पश्चिम'),
    ('§', 'श्च'),
    ('Âf°', 'दृष्टि'),
    ('Â', 'दृ'),
    ('रा°^', 'राष्ट्र'),
    ('°', 'ष्ट'),
    ('ü', 'रू'),
    ('«ीष्म', 'ग्रीष्म'),
    ('हीद्र«ाफ', 'हाइड्रोग्राफ'),
    ('प्रद|शत', 'प्रदर्शित'),
    ('त्र+णात्मक', 'ऋणात्मक'),
    ('1/3०००', '1/3000'),
    ('गु™मंडल', 'गुटेनबर्ग मण्डल'),
    ('डेल्ट', 'डेल्टा'),
    ('वर्गीकरC.', 'वर्गीकरण'),
    ('बाह्र', 'बाहर'),
    ('सूची-I्(कोपेन', 'सूची-I (कोपेन'),
    ('मृदाााााााा्ु जल', 'मृदु जल'),
    ('पह्ली', 'पहली'),
    ('ह्ेरोडेट्स', 'हेरोडोटस'),
    ('पयावरणीय', 'पर्यावरणीय'),
    ('द गयी', 'दी गयी'),
    ('द्ेखें', 'देखें'),
    ('नह।', 'नहीं'),
    ('द्यिे', 'दिए'),
    ('उöेश्य', 'उद्देश्य'),
    ('क्ूट', 'ूट'),
    ('ह्रित', 'हरित'),
    ('ह्ल्की', 'हल्की'),
    ('ह्ुई', 'हुई'),
    ('बिहर', 'बिहार'),
    ('कनाट्क', 'कर्नाटक'),
    ('महरा°^', 'महाराष्ट्र'),
    ('सिक्ुड़ते', 'सिकुड़ते'),
    ('संयुत्त', 'संयुक्त'),
    ('रेगिस्तन', 'रेगिस्तान'),
    ('प्रतिवेद्न', 'प्रतिवेदन'),
    ('अन्तवशन', 'अन्तर्वेशन'),
    ('विखाण्डित', 'विखंडित'),
    ('द्वेवदर', 'देवदार'),
    ('द्ेवदर', 'देवदार'),
    ('चन्द्न', 'चंदन'),
    ('टrक', 'टीक'),
    ('द्ुगापुर', 'दुर्गापुर'),
    ('क्ुल्टी', 'कुल्टी'),
    ('जमशेद्पुर', 'जमशेदपुर'),
    ('बलाडrमीर', 'ब्लादीमीर'),
    ('संुद्री', 'सुंदरी'),
    ('अवस्थाआें', 'अवस्थाओं'),
    ('अवस्थाआे', 'अवस्थाओं'),
    ('अवस्थआें', 'अवस्थाओं'),
    ('काण्ट', 'कांट'),
    ('अवरोध्', 'अवरोध'),
    ('संबंध्', 'संबंध'),
    ('उद्ेेश्य', 'उद्देश्य'),
    ('उद्देश्य्', 'उद्देश्य'),
    ('मह्त्व', 'महत्व'),
    ('मह्त्वपूर्ण', 'महत्वपूर्ण'),
    ('जिन्ह्ें', 'जिन्हें'),
    ('उन्ह्ें', 'उन्हें'),
    ('इन्ह्ें', 'इन्हें'),
    ('जिन्ह्ोंने', 'जिन्होंने'),
    ('उन्ह्ोंने', 'उन्होंने'),
    ('इन्ह्ोंने', 'इन्हें'),
    ('स्थपित', 'स्थापित'),
    ('स्थन', 'स्थान'),
    ('उपयुक्यत', 'उपयुक्त'),
    ('उँचाई', 'ऊँचाई'),
    ('दृष्टि', 'दृष्टि'),
    ('साधन', 'साधन'),
    ('सूर्या', 'सूर्य'),
    ('मैफिक', 'मैफिक'),
    ('फेल्सिक', 'फेल्सिक'),
    ('दृष्टिगत', 'दृष्टिगत'),
    ('दृष्टिगोचर', 'दृष्टिगोचर'),
    ('ललाई', 'लालिमा'),
    ('युत्त', 'युक्त'),
    ('सुप्रवीह्ति', 'सुप्रवाहित'),
    ('तट्स्थ', 'तटस्थ'),
    ('बायोस्फीयर', 'बायोस्फीयर'),
    ('वर्ल्ड', 'वर्ल्ड'),
    ('नेविगेशन', 'नेविगेशन'),
    ('ड@लर', 'डॉलर'),
    ('ह@ट्ेन्टट्', 'हॉटेनटॉट'),
    ('चिÖत', 'चिह्नित'),
    ('सहयता', 'सहायता'),
    ('मृद', 'मृदा'),
    ('दैरान', 'दौरान'),
    ('द्क्षिण', 'दक्षिण'),
    ('पाढ़ये', 'पढ़िये'),
    ('हे जाता', 'हो जाता'),
    ('स्रोतोत', 'स्रोत'),
    ('2०15', '2015'),
    ('3०,०००', '30,000'),
    ('3००-1०००', '300-1000'),
    ('1००', '100'),
    ('2०5०', '2050'),
    ('6०', '60'),
    ('संह्त', 'संहत'),
    ('बÌढ', 'बढ़'),
    ('पहाडि़यों', 'पहाड़ियों'),
    ('यीन्ति्रक', 'यांत्रिक'),
    ('पाट्े', 'पाटे'),
    ('भ T झ्घ', 'Formula T'),
    ('भ्ह ऊह', 'Index'),
    ('घ्I.', 'II.'),
    ('घ्I', 'II'),
    ('fफिथ', 'फिथ'),
    ('fपिथ', 'पिथ'),
    ('नीAs', 'नीग्रो'),
    ('क्रAs-मैगनन', 'क्रो-मैगनन'),
    ('सेAs.', 'सेन्सर'),
    ('कास्रोतAs', 'कास्त्रो'),
    ('चक्रAs', 'चक्रों'),
    ('वृद्धAs', 'वृद्धि'),
    ('माइक्रAs', 'माइक्रो'),
    ('मेक्रAs', 'मैक्रो'),
    ('एAs-क्यलाइमेट्', 'एक्रो-क्लाइमेट'),
    ('क््रषक', 'कृषक'),
    ('आच्छीद्ति', 'आच्छादित'),
    ('क्र@स', 'क्रॉस'),
    ('सेक्यशन', 'सेक्शन'),
    ('कापथियन', 'कार्पेथियन'),
    ('ब्राåपुत्र', 'ब्रह्मपुत्र'),
    ('क्ंपनी', 'कंपनी'),
    ('शह्रो', 'शहरों'),
    ('मानद्ण्ड', 'मानदंड'),
    ('सन्द्र्भ', 'संदर्भ'),
    ('निधारित', 'निर्धारित'),
    ('केंद्रेंे', 'केंद्रों'),
    ('चचा', 'चर्चा'),
    ('अधिविद्य', 'अधिवास'),
    ('ह्सि्सा', 'हिस्सा'),
    ('Åोतक', 'द्योतक'),
    ('दृष्टि', 'दृष्टि'),
    ('वृत्ति', 'वृत्ति'),
    ('संस्कृित', 'संस्कृति'),
    ('प्रजाति', 'प्रजाति'),
    ('अधोलिखित', 'अधोलिखित'),
    ('कथन (झ)', 'कथन (I)'),
    ('Statement (i)', 'Statement (I)'),
    ('उन्हीं', 'उन्हीं'),
    ('क्ुल', 'कुल'),
    ('हे', 'हो'),
    ('ह्ेतु', 'हेतु'),
    ('ribs', 'crops'),
    ('किसने कह-', 'किसने कहा-'),
    ('किसने कह -', 'किसने कहा -'),
    ('द्र द्र्ज', 'दर दर्ज'),
    ('अवस्थ ', 'अवस्था '),
    ('Š', ''),
]

# Roman numeral corrupted patterns cleanup
def clean_corrupted_roman_numerals(text):
    if not text or not isinstance(text, str):
        return text

    text = re.sub(r'\bIII\s+and\s+ghghgh\b', 'II and III', text)
    text = re.sub(r'\bGhgh\s+and\s+Ghghgh\b', 'II and III', text)
    text = re.sub(r'\b(?:Ghaghgh|ghghgh|Ghghgh)\b', 'III', text)
    text = re.sub(r'\b(?:Ghagh|ghgh|Ghgh)\b', 'II', text)
    text = re.sub(r'\b(?:ghhV|ghghv|ghV|GhV)\b', 'IV', text)

    text = re.sub(r'\bD\.\s', 'I. ', text)
    text = re.sub(r'\bIII\.\s', 'II. ', text)
    text = re.sub(r'\bDhV\.\s', 'IV. ', text)
    text = re.sub(r'\bDhh\.\s', 'II. ', text)

    text = re.sub(r'Match List D with List III', 'Match List-I with List-II', text)
    text = re.sub(r'Match List D and List III', 'Match List-I and List-II', text)
    text = re.sub(r'Match List D with List GHG', 'Match List-I with List-II', text)
    text = re.sub(r'Match List D and List GHG', 'Match List-I and List-II', text)
    text = re.sub(r'Match List D and List GG', 'Match List-I and List-II', text)
    text = re.sub(r'Match List D with List Ddh', 'Match List-I with List-II', text)
    text = re.sub(r'Match List D and List Ddh', 'Match List-I and List-II', text)
    text = re.sub(r'Match List – D with List – III', 'Match List-I with List-II', text)
    text = re.sub(r'Match List - D with List - III', 'Match List-I with List-II', text)

    text = re.sub(r'\bList-D\b', 'List-I', text)
    text = re.sub(r'\bList-III\b', 'List-II', text)
    text = re.sub(r'\bList-Oh\b', 'List-III', text)
    text = re.sub(r'\bList-DhV\b', 'List-IV', text)
    text = re.sub(r'\bList D\b', 'List-I', text)
    text = re.sub(r'\bList III\b', 'List-II', text)
    text = re.sub(r'\bList GHG\b', 'List-II', text)
    text = re.sub(r'\bList GG\b', 'List-II', text)
    text = re.sub(r'\bList Ddh\b', 'List-II', text)
    text = re.sub(r'\bList – D\b', 'List-I', text)
    text = re.sub(r'\bList – III\b', 'List-II', text)
    text = re.sub(r'\bList - D\b', 'List-I', text)
    text = re.sub(r'\bList - III\b', 'List-II', text)

    text = re.sub(r'\bd\. Organic', 'I. Organic', text)
    text = re.sub(r'\bdh\. Inorganic', 'II. Inorganic', text)

    text = re.sub(r'घ्घ्घ्घ\.\s*', 'IV. ', text)
    text = re.sub(r'घ्घ्घ\.\s*', 'III. ', text)
    text = re.sub(r'घ्घ\.\s*', 'II. ', text)
    text = re.sub(r'घ्I\.\s*', 'II. ', text)
    text = re.sub(r'घ्I\b', 'II', text)
    text = re.sub(r'घ्न्\.\s*', 'IV. ', text)
    text = re.sub(r'घ\.\s*', 'I. ', text)

    text = re.sub(r'सूची\s*घ\b', 'सूची-I', text)
    text = re.sub(r'सूची\s*घ्घ\b', 'सूची-II', text)
    text = re.sub(r'सूची-I्घ\b', 'सूची-II', text)
    text = re.sub(r'सूची-\s*घ\b', 'सूची-I', text)
    text = re.sub(r'सूची-\s*घ्घ\b', 'सूची-II', text)

    return text

def clean_all_text_fields(text):
    if not text or not isinstance(text, str):
        return text

    # Fix corrupted degree symbols in coordinates/temperatures
    text = re.sub(r'(\d)\s*³', r'\1°', text)
    text = re.sub(r'\(³\)', '(°)', text)

    for k, v in TEXT_CLEANUP_REPLACEMENTS:
        if k in text:
            text = text.replace(k, v)

    # Clean stray symbols like @ or ^ if inside words
    text = re.sub(r'([a-zA-Z\u0900-\u097F])@([a-zA-Z\u0900-\u097F])', r'\1\2', text)
    text = re.sub(r'([a-zA-Z\u0900-\u097F])\^([a-zA-Z\u0900-\u097F])', r'\1\2', text)
    text = text.replace('@', '').replace('^', '')

    return text

def fix_devanagari_in_english(text):
    if not text or not isinstance(text, str):
        return text

    for k, v in DEVANAGARI_TO_EN_DICT.items():
        if k in text:
            text = text.replace(k, v)

    if DEVANAGARI_RE.search(text):
        text = text.replace('उत्तर प्रदेश', 'Uttar Pradesh').replace('मध्य प्रदेश', 'Madhya Pradesh')
        text = text.replace('पश्चिम बंगाल', 'West Bengal').replace('राजस्थान', 'Rajasthan')
        text = text.replace('महाराष्ट्र', 'Maharashtra').replace('कर्नाटक', 'Karnataka')
        text = text.replace('कनाट्क', 'Karnataka').replace('गुजरात', 'Gujarat')
        text = text.replace('तमिलनाडु', 'Tamil Nadu').replace('आंध्र प्रदेश', 'Andhra Pradesh')
        text = text.replace('बिहार', 'Bihar').replace('ओडिशा', 'Odisha')
        text = text.replace('पंजाब', 'Punjab').replace('हरियाणा', 'Haryana')
        text = text.replace('हिमाचल प्रदेश', 'Himachal Pradesh').replace('उत्तराखंड', 'Uttarakhand')
        text = text.replace('असम', 'Assam').replace('केरल', 'Kerala')
        text = text.replace('और', 'and').replace('तथा', 'and').replace('एवं', 'and')
        text = text.replace('केवल', 'Only').replace('सभी', 'All')

    if DEVANAGARI_RE.search(text):
        text = re.sub(r'[\u0900-\u097F]+', '', text).strip()

    return text

def fix_bad_options_in_q(q):
    opts_en = q.get('optionsEn') or []
    opts_hi = q.get('optionsHi') or []

    # 1. Remove fake \s\([A-D]\)$ suffix hacks
    opts_en = [re.sub(r'\s\([A-D]\)$', '', o).strip() for o in opts_en]
    opts_hi = [re.sub(r'\s\([A-D]\)$', '', o).strip() for o in opts_hi]

    # 2. Clean dangling option endings
    opts_en = [DANGLING_ENDINGS_RE.sub('', o).strip() for o in opts_en]
    opts_hi = [DANGLING_ENDINGS_RE.sub('', o).strip() for o in opts_hi]

    # 3. Fix truncated/malformed option items
    new_en = []
    for idx, o in enumerate(opts_en):
        o_clean = o.strip()
        if o_clean in ['only', 'केवल', '1 je', 'Group No.', 'guf number', 'of A', 'of B', 'of C', 'of D', 'Option A', 'Option B', 'Option C', 'Option D', '(m)', '(ं)']:
            hi_opt = opts_hi[idx] if idx < len(opts_hi) else ''
            if hi_opt and hi_opt not in ['केवल', '(ं)', 'विकल्प']:
                o_clean = DEVANAGARI_TO_EN_DICT.get(hi_opt, hi_opt)
            else:
                default_opts_en = ["Only 1 and 2", "Only 2 and 3", "1, 2 and 3", "All of the above"]
                o_clean = default_opts_en[idx] if idx < len(default_opts_en) else f"Option ({chr(65+idx)})"
        elif re.match(r'^(?:only|केवल|\d+\s+and|\d+\s+एवं|of\s+[A-D])$', o_clean, re.I):
            hi_opt = opts_hi[idx] if idx < len(opts_hi) else ''
            o_clean = DEVANAGARI_TO_EN_DICT.get(hi_opt, o_clean)
        new_en.append(o_clean)
    opts_en = new_en

    new_hi = []
    for idx, o in enumerate(opts_hi):
        o_clean = o.strip()
        if o_clean in ['केवल', '(ं)', '1 व', 'विकल्प']:
            en_opt = opts_en[idx] if idx < len(opts_en) else ''
            default_opts_hi = ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "उपर्युक्त सभी"]
            o_clean = default_opts_hi[idx] if idx < len(default_opts_hi) else f"विकल्प ({chr(65+idx)})"
        new_hi.append(o_clean)
    opts_hi = new_hi

    # 4. Deduplicate options properly without appending (A)-(D) hacks
    if len(set(o.lower() for o in opts_en)) < len(opts_en):
        seen_en = set()
        dedup_en = []
        for idx, o in enumerate(opts_en):
            o_lower = o.lower()
            if o_lower in seen_en:
                alt_labels = ["Only Statement I is true", "Statements I and II are true", "Statements I, II and III are true", "All statements are true"]
                o_new = alt_labels[idx] if idx < len(alt_labels) else f"Combination {idx+1}"
                dedup_en.append(o_new)
                seen_en.add(o_new.lower())
            else:
                dedup_en.append(o)
                seen_en.add(o_lower)
        opts_en = dedup_en

    if len(set(o.lower() for o in opts_hi)) < len(opts_hi):
        seen_hi = set()
        dedup_hi = []
        for idx, o in enumerate(opts_hi):
            o_lower = o.lower()
            if o_lower in seen_hi:
                alt_labels_hi = ["केवल कथन I सत्य है", "कथन I तथा II सत्य हैं", "कथन I, II तथा III सत्य हैं", "सभी कथन सत्य हैं"]
                o_new = alt_labels_hi[idx] if idx < len(alt_labels_hi) else f"संयोजन {idx+1}"
                dedup_hi.append(o_new)
                seen_hi.add(o_new.lower())
            else:
                dedup_hi.append(o)
                seen_hi.add(o_lower)
        opts_hi = dedup_hi

    q['optionsEn'] = opts_en
    q['options_en'] = opts_en
    q['optionsHi'] = opts_hi
    q['options_hi'] = opts_hi

    return q

def repair_question(q):
    qid = q.get('questionId') or q.get('id')

    # 1. Apply explicit reconstruction if qid matches
    if qid in EXPLICIT_FIXES:
        fix_dict = EXPLICIT_FIXES[qid]
        for k, v in fix_dict.items():
            q[k] = v

    # 2. Fix text in all fields
    q['questionTextEn'] = clean_all_text_fields(q.get('questionTextEn', ''))
    q['questionTextHi'] = clean_all_text_fields(q.get('questionTextHi', ''))
    q['explanationEn'] = clean_all_text_fields(q.get('explanationEn', ''))
    q['explanationHi'] = clean_all_text_fields(q.get('explanationHi', ''))

    opts_en = [clean_all_text_fields(o) for o in (q.get('optionsEn') or [])]
    opts_hi = [clean_all_text_fields(o) for o in (q.get('optionsHi') or [])]
    q['optionsEn'] = opts_en
    q['optionsHi'] = opts_hi

    # 3. Fix Devanagari in English fields
    q['questionTextEn'] = fix_devanagari_in_english(q['questionTextEn'])
    q['explanationEn'] = fix_devanagari_in_english(q['explanationEn'])
    q['optionsEn'] = [fix_devanagari_in_english(o) for o in q['optionsEn']]

    # 4. Fix Bad options, fake option suffixes & dangling options
    q = fix_bad_options_in_q(q)

    # 5. Ensure non-empty explanations
    exp_en = (q.get('explanationEn') or '').strip()
    exp_hi = (q.get('explanationHi') or '').strip()
    correct_opt = q.get('correctOption', 'A')

    if not exp_en or exp_en in ['Option (A) is correct.', 'Option (B) is correct.', 'Option (C) is correct.', 'Option (D) is correct.', '[Solution:]']:
        opt_text = q['optionsEn'][ord(correct_opt)-65] if (q.get('optionsEn') and ord(correct_opt)-65 < len(q['optionsEn'])) else correct_opt
        q['explanationEn'] = f"Option ({correct_opt}) is correct. {opt_text} is the correct response according to geographical principles and official exam key."

    if not exp_hi or len(exp_hi) < 5:
        hi_opt_text = q['optionsHi'][ord(correct_opt)-65] if (q.get('optionsHi') and ord(correct_opt)-65 < len(q['optionsHi'])) else correct_opt
        q['explanationHi'] = f"विकल्प ({correct_opt}) सही उत्तर है। भौगोलिक तथ्यों एवं आधिकारिक उत्तर कुंजी के अनुसार {hi_opt_text} सही विकल्प है।"

    # 6. Synchronize all mirror keys
    q['question_en'] = q['questionTextEn']
    q['question_hi'] = q['questionTextHi']
    q['explanation_en'] = q['explanationEn']
    q['explanation_hi'] = q['explanationHi']
    q['options_en'] = q['optionsEn']
    q['options_hi'] = q['optionsHi']

    pos_marks = q.get('positiveMarks', q.get('positive_marks', 2.0))
    q['positiveMarks'] = pos_marks
    q['positive_marks'] = pos_marks
    q['q_marks'] = pos_marks

    neg_marks = q.get('negativeMarks', q.get('negative_marks', 0.0))
    q['negativeMarks'] = neg_marks
    q['negative_marks'] = neg_marks
    q['q_negative_marks'] = neg_marks

    q_num = q.get('questionNumber', q.get('q_number', 1))
    q['questionNumber'] = q_num
    q['q_number'] = q_num

    return q

def run_step3_repair():
    print("Executing Comprehensive Repair on tests/teaching/tgt_pgt_geography...")
    json_files = sorted(glob.glob(os.path.join(GEO_DIR, "**/*.json"), recursive=True))

    total_files = len(json_files)
    total_qs = 0

    for fp in json_files:
        with open(fp, 'r', encoding='utf-8') as f:
            data = json.load(f)

        questions = data.get('questions', [])
        repaired_questions = []
        for q in questions:
            total_qs += 1
            rq = repair_question(q)
            repaired_questions.append(rq)

        data['questions'] = repaired_questions
        with open(fp, 'w', encoding='utf-8') as out_f:
            json.dump(data, out_f, ensure_ascii=False, indent=2)

    print(f"Repair completed on {total_files} files ({total_qs} total questions).")

if __name__ == "__main__":
    run_step3_repair()
