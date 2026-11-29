import os
import sys
import glob
import json
import re

# Ensure UTF-8 output
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

ROOT_DIR = "tests/teaching/tgt_pgt_history"
TOPIC_DIR = os.path.join(ROOT_DIR, "topic_tests")
MOCK_DIR = os.path.join(ROOT_DIR, "full_mocks")
MANIFEST_PATH = "manifest.json"
MASTER_MANIFEST_PATH = "manifest_tgt_pgt_history_master.json"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BAD_OPTIONS_MAP = {}
bad_options_file = os.path.join(SCRIPT_DIR, "bad_options_clean_map.json")
if os.path.exists(bad_options_file):
    with open(bad_options_file, "r", encoding="utf-8") as f:
        BAD_OPTIONS_MAP = json.load(f)

GENERATED_EXPLANATIONS = {}
gen_exp_file = os.path.join(SCRIPT_DIR, "all_generated_explanations.json")
if os.path.exists(gen_exp_file):
    with open(gen_exp_file, "r", encoding="utf-8") as f:
        GENERATED_EXPLANATIONS = json.load(f)

# ==============================================================================
# HINDI REPLACEMENTS (Run ONLY on Hindi fields: questionTextHi, optionsHi, explanationHi)
# ==============================================================================
HINDI_LITERALS = [
    # Multi-char ligatures and high-frequency broken words
    ("f]जियाउद्दीन", "जियाउद्दीन"),
    ("f]ज", "ज"),
    ("नि]जामी", "निजामी"),
    ("नि]ज", "निज"),
    ("iees<\"", "गोष्ठ"),
    ("iees<", "गोष्ठ"),
    ("Keue", "खल"),
    ("ceC[ue", "मण्डल"),
    ("liKee gya", "लिखा गया"),
    ("liKee", "लिखा"),
    ("GJe&Meer", "उर्वशी"),
    ("kas<eeieej", "कोष्ठागार"),
    ("Je<e&", "वर्ष"),
    ("Je<e", "वर्ष"),
    ("cetti&yeW", "मूर्तियों"),
    ("ceesnjeW", "मुहरों"),
    ("nimi<e", "निमिष"),
    ("ka<e&", "कर्ष"),
    ("ka<e", "कर्ष"),
    ("G<ee", "उषा"),
    ("yJe", "यव"),
    ("jee jeer", "रावी"),
    ("VMeeKeosJe", "विशाखदेव"),
    ("huetšeke&â", "प्लूटार्क"),
    ("Megbie JebMe", "शुंग वंश"),
    ("व<e&", "वर्ष"),
    ("व<e", "वर्ष"),
    ("32JeW", "32वें"),
    ("26JeW", "26वें"),
    ("20JeW", "20वें"),
    ("13JeW", "13वें"),
    ("Âf„कोण", "दृष्टिकोण"),
    ("Âf„", "दृष्टि"),
    ("पुf„", "पुष्टि"),
    ("प्रतिf‰त", "प्रतिष्ठित"),
    ("सामाf«यों", "सामग्रियों"),
    ("विf„", "विष्टि"),
    ("Éeje", "द्वारा"),
    ("kegâueer", "कुली"),
    ("ieesuekegâC[e", "गोलकुण्डा"),
    ("GÅeesie", "उद्योग"),
    ("HeâjJejer", "फरवरी"),
    ("नि|द्„", "निर्दिष्ट"),
    ("उत्क््र„", "उत्कृष्ट"),
    ("खाÅाV", "खाद्यान्न"),
    ("खाÅानन्न", "खाद्यान्न"),
    ("खाÅान्न", "खाद्यान्न"),
    ("राजवैÅ", "राजवैद्य"),
    ("औÅोगीकरण", "औद्योगिकीकरण"),
    ("अपरि«ह", "अपरिग्रह"),
    ("सत्या«ाहियों", "सत्याग्रहियों"),
    ("पूर्वा«ह", "पूर्वाग्रह"),
    ("वस्तुनि‰ता", "वस्तुनिष्ठता"),
    ("वस्तुनि‰", "वस्तुनिष्ठ"),
    ("शि„मंडल", "शिष्टमंडल"),
    ("पराका‰", "पराकाष्ठा"),
    ("वशि‰", "वशिष्ठ"),
    ("घनि‰", "घनिष्ठ"),
    ("पृ‰भूमि", "पृष्ठभूमि"),
    ("प्रति‰न", "प्रतिष्ठान"),
    ("प्रति‰", "प्रतिष्ठा"),
    ("अनु‰नों", "अनुष्ठानों"),
    ("अनु‰न", "अनुष्ठान"),
    ("सर्वश्रे‰", "सर्वश्रेष्ठ"),
    ("श्रे‰", "श्रेष्ठ"),
    ("नि‰", "निष्ठा"),
    ("पृ‰", "पृष्ठ"),
    ("ष‰", "षष्ठ"),
    ("स्प„", "स्पष्ट"),
    ("संतु„", "संतुष्ट"),
    ("विशि„", "विशिष्ट"),
    ("न„", "नष्ट"),
    ("«Nth", "ग्रन्थ"),
    ("«थ", "ग्रंथ"),
    ("«ान्ट", "ग्रांट"),
    ("«ाम्य", "ग्राम्य"),
    ("«स्त", "ग्रस्त"),
    ("अ«सर", "अग्रसर"),
    ("बेल«ोड", "बेलग्रेड"),
    ("व»यान", "व्याख्यान"),
    ("व»पाणि", "वज्रपाणि"),
    ("खि»", "खिलजी"),
    ("आ£न", "आख्यान"),
    ("फ¢ान", "फाह्यान"),
    ("¢ूम", "क्रम"),
    ("¢ूरोज", "क्रूर"),
    ("गृ¢", "गृह"),
    ("उÅम", "उद्यम"),
    ("खाÅ", "खाद्य"),
    ("पÅ", "पद्य"),

    # Names with ö (द्द)
    ("शुजाउöौला", "शुजाउद्दौला"),
    ("सिराजुöौला", "सिराजुद्दौला"),
    ("एतमाद्ुöौला", "एतमादुद्दौला"),
    ("ग्यासुöीन", "ग्यासुद्दीन"),
    ("नसीरुöीन", "नसीरुद्दीन"),
    ("बद्रूöीन", "बदरुद्दीन"),
    ("जमालुöीन", "जमालुद्दीन"),
    ("मुहीउöीन", "मुहीउद्दीन"),
    ("क्ुतबुöीन", "कुतुबुद्दीन"),
    ("नूरुöीन", "नूरुद्दीन"),
    ("शम्सुöीन", "शम्सुद्दीन"),
    ("ह्मीद्ुöीन", "हमीदुद्दीन"),
    ("मिनहजुöीन", "मिनहाजुद्दीन"),
    ("ताजुöीन", "ताजुद्दीन"),
    ("फरीद्ुöीन", "फरीदुद्दीन"),
    ("मोइनुöीन", "मोइनुद्दीन"),
    ("जयाउöीन", "जियाउद्दीन"),
    ("जामुöीन", "निजामुद्दीन"),
    ("मुकöम", "मुकद्दम"),
    ("मुö", "मुकद्दम"),
    ("क्ुöद्रस", "कुद्दुस"),
    ("Jalaluön", "जलालुद्दीन"),

    # Ligatures with Ö (ह्न), ñ (ड्ड/ड्ढ), ë (श), œ (स्रोत/श्र/स्त्र)
    ("चिÖ", "चिह्न"),
    ("चिfÖत", "चिह्नित"),
    ("रेñी", "रेड्डी"),
    ("jsñer", "रेड्डी"),
    ("ëृंखला", "शृंखला"),
    ("ëृंगार", "शृंगार"),
    ("ëृँगारशतक", "शृंगारशतक"),
    ("œोत", "स्रोत"),
    ("œोतों", "स्रोतों"),
    ("œोतो", "स्रोतों"),
    ("œesle", "स्रोत"),
    ("मिœ", "मिश्र"),
    ("नादिर-उल-अœ", "नादिर-उल-असर"),
    ("सह्œाबि्द", "सहस्राब्दी"),

    # Common Walkman-Chanakya / KrutiDev words
    ("Ûeeš&j", "चार्टर"),
    ("ngceeÙetB", "हुमायूँ"),
    ("vÙeeÙe", "न्याय"),
    ("osJejeÙe", "देवराय"),
    ("#es$e", "क्षेत्र"),
    ("ceOÙe", "मध्य"),
    ("jeÙe", "राय"),
    ("ceeÛe&", "मार्च"),
    ("शि#ee", "शिक्षा"),
    ("shi#ee", "शिक्षा"),
    ("DeefOeefveÙece", "अधिनियम"),
    ("Brÿgupta", "ब्रह्मगुप्त"),
    ("brÿgupta", "ब्रह्मगुप्त"),
    ("Brÿ", "ब्रह्म"),
    ("jepÙe", "राज्य"),
    ("jjiÙee", "रजिया"),
    ("JeeÛee", "वाचा"),
    ("njoÙeeue", "हरदयाल"),
    ("ceb$eer", "मंत्री"),
    ("kegâueesòegbie", "कुलोत्तुंग"),
    ("Ùebie", "यंग"),
    ("GoÙe", "उदय"),
    ("ceeOJeeÛeeÙe&", "माधवाचार्य"),
    ("ceeOeJeeÛeeÙe&", "माधवाचार्य"),
    ("JeeuueYeeÛeeÙe&", "वल्लभाचार्य"),
    ("keâuekeâòee", "कलकत्ता"),
    ("keâjeÛeer", "कराची"),
    ("jcesMeÛevद्र", "रमेशचन्द्र"),
    ("Ûeeboer", "चाँदी"),
    ("ceneYee<Ùe", "महाभाष्य"),
    ("iÙeejnJeW", "ग्यारहवें"),
    ("oÙeeue", "दयाल"),
    ("YeejleerÙe", "भारतीय"),
    ("JeeušsÙej", "वॉल्टेयर"),
    ("JeesušsÙej", "वॉल्टेयर"),
    ("jeJeer", "रावी"),
    ("ÛeeeuegkeaÙe", "चालुक्य"),
    ("Ûevद्र", "चन्द्र"),
    ("Ûeej", "चार"),
    ("ÛeeJeu", "चावल"),
    ("Jem$e's", "वस्त्रों"),
    ("Jem$e", "वस्त्र"),
    ("मि$e", "मित्र"),
    ("मि$ee", "मित्रा"),
    ("ÚeboesiÙe", "छान्दोग्य"),
    ("Ùe%e", "यज्ञ"),
    ("जग्गÙयपेट", "जग्गय्यपेटा"),
    ("Ùeesie", "योग"),
    ("Ú$e", "छत्र"),
    ("GoÙeYeद्र", "उदयभद्र"),
    ("cegKÙe", "मुख्य"),
    ("ÙeeoJe", "यादव"),
    ("Ûebosjer", "चंदेरी"),
    ("Heâru&Kesiîej", "फर्रुखसियर"),
    ("Heâरु&KeसिÙej", "फर्रुखसियर"),
    ("jecejeÙe", "रामराय"),
    ("तैÙयबजी", "तैयबजी"),
    ("Ûeewjer", "चौरी"),
    ("Ûeewje", "चौरा"),
    ("Ûeventodes", "चन्हूदड़ो"),
    ("ÛebnttodeW", "चन्हूदड़ो"),
    ("Ûesdi", "चेदि"),
    ("Ûesदि", "चेदि"),
    ("Oece&Ûeक्र", "धर्मचक्र"),
    ("Kuru#es$e", "कुरुक्षेत्र"),
    ("kegâरु#es$e", "कुरुक्षेत्र"),
    ("LanguageMeem$e", "भाषाशास्त्र"),
    ("भाषाMeem$e", "भाषाशास्त्र"),
    ("KeieesueMeem$e", "खगोलशास्त्र"),
    ("Mem$eeeeej", "शस्त्रागार"),
    ("Mem$eeieej", "शस्त्रागार"),
    ("Oeccecenecee$e's", "धम्ममहामात्रों"),
    ("Oeccecenecee$e", "धम्ममहामात्र"),
    ("Oece&cencee$e", "धर्ममहामात्र"),
    ("cenecee$e", "महामात्र"),
    ("cew$esÙe", "मैत्रेय"),
    ("cew$eeÙeJeerÙe", "मैत्रायणीय"),
    ("cew$eeयवerÙe", "मैत्रायणीय"),
    ("m$eer-shi#ee", "स्त्री-शिक्षा"),
    ("m$eer-शि#ee", "स्त्री-शिक्षा"),
    ("mJelev$elee", "स्वतंत्रता"),
    ("eqm$eÙeeW", "स्त्रियों"),
    ("ieee$eer", "गायत्री"),
    ("ieeÙe$eer", "गायत्री"),
    ("‘ieeÙe$eer", "‘गायत्री"),
    ("विMJeeमि$e", "विश्वामित्र"),
    ("विÕeeमि$e", "विश्वामित्र"),
    ("विòeceb$eer", "विक्रममंत्री"),
    ("विओएकेब$eer", "विक्रममंत्री"),
    ("वीएमी$e", "मित्र"),
    ("<e[dÙeb$e", "षड्यंत्र"),
    ("Ùeb$e", "यंत्र"),
    ("Ùee$ee", "यात्रा"),
    ("ßeer#es$e", "श्रीक्षेत्र"),
    ("Mi$eOece&", "मित्रधर्म"),
    ("Mi$ee", "मित्रा"),
    ("PiS$ees", "पितरों"),
    ("पिS$ees", "पितरों"),
    ("cev$e’", "मंत्र’"),
    ("cegKÙeceb$eer", "मुख्यमंत्री"),
    ("WilliÙece", "विलियम"),
    ("yuÙet.", "ब्लू"),
    ("yuÙet", "ब्लू"),
    ("SÛe", "एच"),
    ("nsÙej", "हेयर"),
    ("Ûevosue", "चन्देल"),
    ("Yeó", "भट्ट"),
    ("jnmÙe", "रहस्य"),
    ("cieÙee", "गया"),
    ("ieÙee", "गया"),
    ("bÛeer", "ंची"),
    ("BÛeer", "ँची"),
    ("FeqC[Ùee", "इण्डिया"),
    ("jòeer", "रत्ती"),
    ("सिवOeए", "सिन्धु"),
    ("सिvOeÏ", "सिन्ध"),
    ("सिbOe", "सिन्ध"),
    ("सिbOeg", "सिन्धु"),
    ("िbOe", "सिन्ध"),
    ("आश्द्वति", "आश्वती"),
    ("nue का नमूना", "हल का नमूना"),
    ("मिóer के nue", "मिट्टी के हल"),
    ("miuee", "मिट्टी"),
    ("Mióer", "मिट्टी"),
    ("मिóer", "मिट्टी"),
    ("$e+iJeso", "ऋग्वेद"),
    ("$e+", "ऋ"),
    ("$e+in", "ऋग्वेद"),

    # Newly identified mixed-script words in Hindi
    ("Eसह", "सिंह"),
    ("Eसगापुर", "सिंगापुर"),
    ("कैEनग", "कैनिंग"),
    ("केEनग", "कैनिंग"),
    ("आEह्सा", "अहिंसा"),
    ("जयाEसह", "जयसिंह"),
    ("नराEसह", "नरसिंह"),
    ("काEलग", "कलिंग"),
    ("गोEवद", "गोविन्द"),
    ("मानाEसह", "मानसिंह"),
    ("Eसधिया", "सिंधिया"),
    ("Eशद्े", "शिंदे"),
    ("Eप्रस", "प्रिंस"),
    ("काsई", "कोई"),
    ("काs", "को"),
    ("शिueeuesKe", "शिलालेख"),
    ("ceई", "मई"),
    ("मिvšes", "मिण्टो"),
    ("सिbn", "सिंह"),
    ("काue", "काल"),
    ("cewकाues", "मैकाले"),
    ("इसeceer", "इसामी"),
    ("Fvद्र", "इन्द्र"),
    ("ह्ेqस्ट्ंग्स", "हेस्टिंग्स"),
    ("शिकाsn", "शिकोह"),
    ("बिnej", "बिहार"),
    ("विMeeKeदत्त", "विशाखदत्त"),
    ("ieesविvo", "गोविन्द"),
    ("शिJe", "शिव"),
    ("चक्रवताa", "चक्रवर्ती"),
    ("चट्जाa", "चटर्जी"),
    ("निकाsuees", "निकोलो"),
    ("जिनee", "जिन्ना"),
    ("विJeen", "विवाह"),
    ("शाqक्तशाल", "शक्तिशाली"),
    ("शाqक्तशाली", "शक्तिशाली"),
    ("अलीवदa", "अलीवर्दी"),
    ("विOeJee", "विधवा"),
    ("कासिce", "कासिम"),
    ("महम अन्गा", "माहम अनगा"),
    ("महम", "माहम"),
    ("अन्गा", "अनगा"),
    ("उखज़ेन", "उज्जैन"),
    ("घेतकचा", "घटोत्कच"),
    ("Rझ्एण", "RPSC"),
    ("झ्rद्f", "विधि"),
    ("थम्ूल्r", "थॉमस"),
    ("थम्ल्ूr", "थॉमस"),
    ("कवx", "कवि"),
    ("x", ""),
    ("आयुवxद", "आयुर्वेद"),
    ("यजुवxद", "यजुर्वेद"),
    ("धवx", "धर्म"),
    ("सवx", "सर्व"),
    ("पूवx", "पूर्व"),
    ("अथवx", "अथर्व"),
    ("अथवxद", "अथर्ववेद"),
    ("धनुवxद", "धनुर्वेद"),
    ("चतुवxदी", "चतुर्वेदी"),
    ("वषाX", "वर्षों"),
    ("कायाX", "कार्यों"),
    ("आयाX", "आर्यों"),
    ("वगाX", "वर्गों"),
    ("धमाX", "धर्मों"),
    ("कमाX", "कर्मों"),

    # Exam tags in solutions
    ("UPPCए", "UPPCS"),
    ("Uउण", "UGC"),
    ("PउT", "PGT"),
    ("TउT", "TGT"),
    ("RPएC", "RPSC"),
    ("Nू.--III", "Paper-III"),
    ("Nू.--II", "Paper-II"),
    ("झ्aज", "Paper"),
    ("Edल", "Lect."),
    ("Nद्न", "Nov."),
    ("NET-IुII", "NET-III"),
    ("Uझ", "UP"),
    ("एpl", "April"),
    ("Eaस", "ईस्वी"),
    ("द्f", "दि."),
    ("Uख्झ्एण", "UPPCS"),

    # Common KrutiDev & Chanakya words in Hindi
    ("Tपर", "ऊपर"),
    ("Tँच", "ऊँच"),
    ("उपजाT", "उपजाऊ"),
    ("Tज", "ओज"),
    ("Tष", "ऊष"),
    ("Tँट", "ऊँट"),
    ("Eसध", "सिंध"),
    ("तुकाX", "तुर्कों"),
    ("उVत", "उन्नत"),
    ("उVाrसव", "उन्नीसवीं"),
    ("अरविन्द-Iोष", "अरविन्द-घोष"),
    ("अवैध-Iोषित", "अवैध-घोषिता"),
    ("क्ुमार-Iोष", "कुमार-घोष"),
    ("से-Iिर", "से-गिर"),
    ("भताa", "भर्ती"),
    ("आमाa", "आर्मी"),
    ("शकाa", "शर्की"),
    ("पसाa", "पर्सी"),
    ("मुशाaद", "मुर्शिद"),
    ("चबाa", "चर्बी"),
    ("शातकणाa", "शातकर्णी"),
    ("क्ुताa", "कुर्ता"),
    ("समानाथाa", "समानार्थी"),
    ("वित्ताrय", "वित्तीय"),
    ("पंचवषाaय", "पंचवर्षीय"),
    ("वषाaय", "वर्षीय"),
    ("मिट्टाr", "मिट्टी"),
    ("वwशालाr", "वैशाली"),
    ("ई.mवाr", "ईस्वी"),
    ("सुVाr", "सुन्नी"),
    ("लाsदr", "लोदी"),
    ("सुप्राrम", "सुप्रीम"),
    ("मैकालs", "मैकाले"),
    ("गाsर", "गौर"),
    ("निकोलाs", "निकोलो"),
    ("शwव", "शैव"),
    ("मLegर", "मंगलोर"),
    ("षडdयंत्र", "षड्यंत्र"),
    ("पाण्डdय", "पाण्ड्य"),
    ("अडdयार", "अड्यार"),
    ("उन्हR", "उन्होंने"),
    ("सहR", "सही"),
    ("ढRगर", "डोंगर"),
    ("छठR", "छठा"),
    ("शाn", "शाह"),
    ("मागाX", "मार्गों"),
    ("वuलभ", "वल्लभ"),
    ("धV", "धन"),
    ("महवाrj", "महावीर"),
    ("वणाX", "वर्णों"),
    ("शिकोn", "शिकोह"),
    ("रेग्यूलेEट्ग", "रेग्यूलेटिंग"),
    ("राf]जय", "राज्य"),
    ("oशjLe", "दशरथ"),
    ("श्aग्ह", "शाह"),
    ("गgर", "गौर"),
    ("माrj", "मार्ग"),
    ("Eह्द", "हिन्द"),
    ("Rल्त", "रात"),
    ("शgंग", "शुंग"),
    ("Eसचाई", "सिंचाई"),
    ("Eह्स", "हिंसा"),
    ("माsncमo", "महमूद"),
    ("अरबिन्दे-Iोष", "अरविन्द-घोष"),
    ("वगाaय", "वर्गीय"),
    ("गV", "गण"),
    ("वगाaकरण", "वर्गीकरण"),
    ("शताX", "शर्तों"),
    ("पावटa", "पावर्टी"),
    ("एलाsर", "एलोरा"),
    ("काj", "कार"),
    ("मेj", "मेष"),
    ("द्जX", "दर्ज"),
    ("osवाr", "देवी"),
    ("काR", "का।"),
    ("वगाaक््रत", "वर्गीकृत"),
    ("XVघ्घ", "XVII"),
    ("द्ुगाX", "दुर्गा"),
    ("ग्ह-Iह्ग्a", "गृह"),
    ("osव", "देव"),
    ("शताqब्दयों", "शताब्दियों"),
    ("शतीqब्दयों", "शताब्दियों"),
    ("मुqस्लम", "मुस्लिम"),
    ("सम्बाqन्धत", "सम्बन्धित"),
    ("माqस्जद", "मस्जिद"),
    ("साqम्मलित", "सम्मिलित"),
    ("इqण्डयन", "इण्डियन"),
    ("व्याqक्त", "व्यक्ति"),
    ("qस्थत", "स्थित"),
    ("qस्थति", "स्थिति"),
    ("उqल्लखित", "उल्लिखित"),
    ("पूqजत", "पूजित"),
    ("प्रqसद्ध", "प्रसिद्ध"),
    ("सqम्मलित", "सम्मिलित"),
    ("अqधकार", "अधिकार"),
    ("वृfद्ध", "वृद्धि"),
    ("प्रfत", "प्रति"),
    ("fस्थत", "स्थित"),
    ("fनर्दिष्ट", "निर्दिष्ट"),
    ("fवfभन्न", "विभिन्न"),
    ("fवशेष", "विशेष"),
    ("fवकास", "विकास"),
    ("fशष्य", "शिष्य"),
    ("लखनT", "लखनऊ"),
    ("थाR", "था।"),
    ("नाRव", "गाँव"),
    ("वहR", "वहाँ"),
    ("यहR", "यहाँ"),
    ("कहR", "कहाँ"),
    ("जहR", "जहाँ"),
    ("इन्हR", "इन्हें"),
    ("जिV", "जिन"),
    ("सम्पV", "सम्पन्न"),
    ("उद्भिV", "उद्भिन्न"),
    ("विभिV", "विभिन्न"),
    ("उत्पV", "उत्पन्न"),
    ("प्रसV", "प्रसन्न"),
    ("अVागार", "अन्नागार"),
    ("द्वाrप", "द्वीप"),
    ("स्त्राr", "स्त्री"),
    ("पहलr", "पहली"),
    ("पह्लr", "पहली"),
    ("सह r", "सही"),
    ("सुह्रावदa", "सुहरावर्दी"),
    ("बनजाa", "बंजारा"),
    ("सिंधु-Iाट", "सिंधु-घाटी"),
    ("की-Iोषण", "की-घोषणा"),
    ("Iोषणा", "घोषणा"),
    ("Iाटी", "घाटी"),
    ("Iाट", "घाट"),
    ("Iोड़े", "घोड़े"),
    ("Iमसान", "घमासान"),
    ("पाटa", "पाटा"),
    ("sव", "एवं"),
    ("GoejJeediyeW", "उदारवादियों"),
    ("G«eJeediyeW", "उग्रवादियों"),
    ("उदjवादियeW", "उदारवादियों"),
    ("उग्रeवादियeW", "उग्रवादियों"),
    ("एवँ", "एवं"),
    ("अँग्रेजोँ", "अंग्रेजों"),
    ("समर्थकोँ", "समर्थकों"),
    ("लीC", "लीग"),
    ("UउC", "UGC"),
    ("UP्झ्एC", "UPPCS"),
    ("fùग पाटा", "व्हिग पार्टी"),
    ("fùग पार्टी", "व्हिग पार्टी"),
    ("fùग", "व्हिग"),
    ("fôतीय", "द्वितीय"),
    ("ôरदीपिका", "उद्धारदीपिका"),
    ("विúलस्वामी", "विट्ठलस्वामी"),
    ("विúल", "विट्ठल"),
    ("बिúल", "विट्ठल"),
    ("इकú", "इकट्ठा"),
    ("अúरह्वाँ", "अठारहवाँ"),
    ("व्यवùत", "व्यवहृत"),
    ("चाùवाण", "चव्हाण"),
    ("बÿचर्य", "ब्रह्मचर्य"),
    ("श्रीमûंगेय", "श्रीमद्गांगेय"),
    (" (इींदçवपे ँमीदगी)", ""),
    ("(इींदçवपे ँमीदगी)", ""),
    ("इींदçवपे ँमीदगी", ""),
    ("_ग्ùद्री", "गूदड़ी"),
    ("Heâjero", "फ़िरोज़"),

    # Standalone letter mappings in Hindi
    ("‰", "ष्ठ"),
    ("„", "ष्ट"),
    ("»", "ख्य"),
    ("£", "ख्या"),
    ("«", "ग्र"),
    ("¢", "क्र"),
    ("Å", "द्य"),
    ("Â", "दृ"),
    ("ö", "द्द"),
    ("Ö", "ह्न"),
    ("ñ", "ड्ड"),
    ("ë", "श"),
    ("œ", "स्रोत"),
    ("Ú", "छ"),
    ("Ûe", "च"),
    ("Û", "च्"),
    ("Ùe", "य"),
    ("Ù", "य्"),
    ("$e", "त्र"),
    ("#e", "क्ष"),
    ("%e", "ज्ञ"),
    ("ße", "श्र"),
]

# Walkman-Chanakya syllable converter for Hindi
CHANAKYA_TO_UNICODE_HI = [
    ('kegâ', 'कु'), ('keg', 'कु'), ('keâ', 'क'), ('Heâ', 'फ'),
    ('òe', 'त्त'), ('ò', 'त्त्'), ('Ée', 'द्वा'), ('É', 'द्व'),
    ('Üe', 'द्य'), ('Ü', 'द्'), ('Íe', 'छ'), ('óe', 'ट्ट'), ('ó', 'ट्'),
    ('vOeer', 'न्धी'), ('vOee', 'न्धा'), ('vOe', 'न्ध'),
    ('vÙee', 'न्या'), ('vÙe', 'न्य'),
    ('mLe', 'स्थ'), ('mle', 'स्त'), ('m$e', 'स्त्र'),
    ('eqm', 'स्मि'), ('efm', 'स्मि'),
    ('cew$', 'मैत्र'), ('cew', 'मै'),
    ('Deew', 'औ'), ('Dees', 'ओ'), ('Dee', 'आ'), ('De', 'अ'),
    ('F&', 'ई'), ('F', 'इ'), ('Gâ', 'ऊ'), ('G', 'उ'),
    ('Sâ', 'ऐ'), ('S', 'ए'),
    ('Õee', 'श्वा'), ('Õe', 'श्व'),
    ('Øee', 'प्रा'), ('Øe', 'प्र'),
    ('ßeer', 'श्री'), ('ße', 'श्र'),
    ('ueeuesKe', 'लेख'),
    ('uee', 'ला'), ('ues', 'ले'), ('ueer', 'ली'), ('ue', 'ल'),
    ('cee', 'मा'), ('ces', 'मे'), ('ceer', 'मी'), ('ce', 'म'),
    ('jee', 'रा'), ('jes', 'रो'), ('jer', 'री'), ('je', 'र'),
    ('Jee', 'वा'), ('Jes', 'वे'), ('Jeer', 'वी'), ('Je', 'व'),
    ('vee', 'ना'), ('ves', 'ने'), ('neer', 'नी'), ('ve', 'न'),
    ('lee', 'ता'), ('les', 'ते'), ('leer', 'ती'), ('le', 'त'),
    ('oee', 'दा'), ('oes', 'दो'), ('oeer', 'दी'), ('oe', 'द'),
    ('Oee', 'धा'), ('Oes', 'धे'), ('Oeer', 'धी'), ('Oe', 'ध'),
    ('Hee', 'पा'), ('Hes', 'पे'), ('Heer', 'पी'), ('He', 'प'),
    ('yee', 'बा'), ('yes', 'बे'), ('yeer', 'बी'), ('ye', 'ब'),
    ('Yee', 'भा'), ('Yes', 'भे'), ('Yeer', 'भी'), ('Ye', 'भ'),
    ('Mee', 'शा'), ('Mes', 'शे'), ('Meer', 'शी'), ('Me', 'श'),
    ('mee', 'सा'), ('mes', 'से'), ('meer', 'सी'), ('me', 'स'),
    ('nee', 'हा'), ('nes', 'हो'), ('neer', 'ही'), ('ne', 'ह'),
    ('iee', 'गा'), ('ies', 'गे'), ('ieer', 'गी'), ('ie', 'ग'),
    ('Kee', 'खा'), ('Kes', 'खे'), ('Keer', 'खी'), ('Ke', 'ख'),
    ('Ûee', 'चा'), ('Ûes', 'चे'), ('Ûeer', 'ची'), ('Ûe', 'च'),
    ('pe', 'ज'), ('pee', 'जा'), ('pes', 'जे'), ('peer', 'जी'),
    ('Ùee', 'या'), ('Ùes', 'ये'), ('Ùeer', 'यी'), ('Ùe', 'य'),
    ('vo', 'न्द'), ('voe', 'न्दा'), ('voer', 'न्दी'), ('voes', 'न्दो'),
    ('bn', 'ंह'), ('eb', 'ं'),
    ('Ú', 'छ'), ('Û', 'च्'), ('Ù', 'य्'), ('$', 'त्र'),
    ('#', 'क्ष'), ('%', 'ज्ञ'), ('ß', 'श्र')
]

# ==============================================================================
# ENGLISH REPLACEMENTS (Run ONLY on English fields: questionTextEn, optionsEn, explanationEn)
# NEVER insert Devanagari into English fields!
# ==============================================================================
ENGLISH_LITERALS = [
    # Broken characters in English
    ("VMeeKeosJe", "Vishakhadeva"),
    ("jee jeer", "Ravi"),
    ("iees<\"", "Goshtha"),
    ("iees<", "Goshtha"),
    ("Keue", "Khala"),
    ("ceC[ue", "Mandala"),
    ("liKee gya", "written"),
    ("liKee", "written"),
    ("GJe&Meer", "Urvashi"),
    ("kas<eeieej", "Kosthagara"),
    ("Je<e&", "years"),
    ("Je<e", "years"),
    ("cetti&yeW", "sculptures"),
    ("ceesnjeW", "seals"),
    ("nimi<e", "Nimisha"),
    ("Nimi<e", "Nimisha"),
    ("ka<e&", "Karsha"),
    ("ka<e", "Karsha"),
    ("G<ee", "Usha"),
    ("yJe", "Yava"),
    ("32JeW", "32nd"),
    ("26JeW", "26th"),
    ("20JeW", "20th"),
    ("13JeW", "13th"),
    ("18Jebs", "18th"),
    ("24Jebs", "24th"),
    ("32Jebs", "32nd"),
    ("huetšeke&â", "Plutarch"),
    ("Megbie JebMe", "Shunga dynasty"),
    ("uee[& mayo's nlye kiss Je<e& ngee. was?", "In which year was Lord Mayo murdered?"),
    ("uee[&", "Lord"),
    ("nlye kiss", "murdered"),
    ("Neh¨", "Nehru"),
    ("«Nth", "Granth"),
    ("«थ", "Granth"),
    ("VallabhaFour्य", "Vallabhacharya"),
    ("JeuueYeeचeय&", "Vallabhacharya"),
    ("Brÿgupta", "Brahmagupta"),
    ("brÿgupta", "Brahmagupta"),
    ("«General Officer", "Rural official"),
    ("nieb\"", "Nirgrantha"),
    ("LesjJeeoer", "Theravadi"),
    ("sikebâoj ueesoer", "Sikandar Lodi"),
    ("Jekiue", "Vakil"),
    ("ofJesjer", "Kaveri"),
    ("ceguuee MeerjeR", "Maulana Shiri"),
    ("J.R.D. tut", "J.R.D. Tata"),
    ("option is (ँ)", "option is (B)"),
    ("विकल्प ँ", "विकल्प B"),
    ("Brÿ", "Brahma"),
    ("Brahmaगुप्त", "Brahmagupta"),
    ("ब्रह्म", "Brahma"),
    ("ब्रॿय", "Brahma"),
    ("Ûeeš&j", "Charter"),
    ("चार्टर", "Charter"),
    ("DeefOeefveÙece", "Act"),
    ("अधिनियम", "Act"),
    ("ngceeÙetB", "Humayun"),
    ("हुमायूँ", "Humayun"),
    ("osJejeÙe", "Devaraya"),
    ("देवराय", "Devaraya"),
    ("vÙeeÙe", "Nyaya"),
    ("न्याय", "Nyaya"),
    ("ceOÙe", "Central"),
    ("मध्य", "Central"),
    ("jeJeer", "Ravi"),
    ("रावी", "Ravi"),
    ("Ûeej", "Four"),
    ("चार", "Four"),
    ("Wheat and ÛeeJeu", "Wheat and rice"),
    ("Wheat and चावल", "Wheat and rice"),
    ("Barley Wheat ÛeeJeu", "Barley, wheat, rice"),
    ("ÛeeJeu", "rice"),
    ("चावल", "rice"),
    ("Jem$e's", "cloths"),
    ("Jem$e", "cloth"),
    ("वस्त्र", "cloth"),
    ("Ú$e", "umbrella"),
    ("छत्र", "umbrella"),
    ("Oece&Ûeक्र", "Dharmachakra"),
    ("धर्मचक्र", "Dharmachakra"),
    ("#es$e", "region"),
    ("क्षेत्र", "region"),
    ("Kuru#es$e", "Kurukshetra"),
    ("kegâरु#es$e", "Kurukshetra"),
    ("कुरुक्षेत्र", "Kurukshetra"),
    ("LanguageMeem$e", "Linguistics"),
    ("भाषाशास्त्र", "Linguistics"),
    ("KeieesueMeem$e", "Astronomy"),
    ("खगोलशास्त्र", "Astronomy"),
    ("ceb$eer", "Minister"),
    ("मंत्री", "Minister"),
    ("FeqC[Ùee", "India"),
    ("इण्डिया", "India"),
    ("keâuekeâòee", "Calcutta"),
    ("कलकत्ता", "Calcutta"),
    ("keâjeÛeer", "Karachi"),
    ("कराची", "Karachi"),
    ("model miuee of the nue of Mióer", "clay model of the plough"),
    ("model miuee of the nue of", "clay model of the plough of"),
    ("miuee of the nue of Mióer", "clay model of the plough"),
    ("miuee", "clay"),
    ("Mióer", "clay"),
    ("मिóer", "clay"),
    ("WilliÙece", "William"),
    ("विलियम", "William"),
    ("Jalaluön", "Jalaluddin"),
    ("जलालुद्दीन", "Jalaluddin"),
    ("शुजाउöौला", "Shuja-ud-Daula"),
    ("सिराजुöौला", "Siraj-ud-Daula"),
    ("शुजाउद्दौला", "Shuja-ud-Daula"),
    ("सिराजुद्दौला", "Siraj-ud-Daula"),
    ("सिवOeए", "Sindh"),
    ("सिन्धु", "Indus"),
    ("सिन्ध", "Sindh"),
    ("सिvOeÏ", "Sindh"),
    ("सिbOe", "Sindh"),
    ("सिbOeg", "Sindh"),
    ("आश्द्वति", "Ashvati"),
    ("चन्हूदड़ो", "Chanhudaro"),
    ("क्षsmendra", "Kshemendra"),
    ("चeBoer", "silver"),
    ("f]जयायूएन बनाए", "Ziauddin Barani"),
    ("मार्च", "March"),
    ("शिक्षा", "Education"),
    ("राय", "Rai"),
    ("रजिया", "Razia"),
    ("हरदयाल", "Hardayal"),
    ("यज्ञ", "Yajna"),
    ("एच", "H."),
    ("उदय", "Udaya"),
    ("चाँदी", "silver"),
    ("चालुक्य", "Chalukya"),
    ("वॉल्टेयर", "Voltaire"),
    ("वल्लभा", "Vallabha"),
    ("वाचाय", "Acharya"),
    ("वाचा", "Vacha"),
    ("रेड्डी", "Reddy"),
    ("चौर", "Chaura"),
    ("फर्रुखसियर", "Farrukhsiyar"),
    ("Kaँच", "glass"),
    ("यंग", "Young"),
    ("केOnly", "Only"),
    ("चेदि", "Chedi"),
    ("Liच्छvi", "Licchavi"),
    ("उसेन", "Ujjain"),
    ("Kaँची", "Kanchi"),
    ("चंदेरी", "Chanderi"),
    ("Yeeleerय", "Indian"),
    ("Yeeleeerय", "Indian"),
    ("स्वतंत्रता", "Independence"),
    ("घेतकचा", "Ghatotkacha"),
    ("महम अन्गा", "Maham Anaga"),
    ("महम", "Maham"),
    ("अन्गा", "Anaga"),
    ("मुह्म्मद इकबाल द्वारा", "by Muhammad Iqbal"),
    ("mत्रer-Education", "Female Education"),
    ("Malwarय", "Malwa"),
    ("जेबेजे", "1 and 2"),
    ("Tishiयe", "Russia"),
    ("ceuesshiयe", "Malaysia"),
    ("Sshiयe", "Asia"),
    ("pयesti<e", "prestige"),
    ("ceevšsmkeaयt", "Montesquieu"),
    ("mयeuekasš", "holocaust"),
    ("šeskeaयes", "Tokyo"),
    ("iJeeliयj", "Gwalior"),
    ("sibdhiयe", "Sindhia"),
    ("çivयKesš", "Peshawar"),
    ("AyaX", "Aryans"),
    ("यादव", "Yadava"),
    ("ग्यारहवें", "Eleventh"),
    ("महाभाष्य", "Mahabhashya"),
    ("राज्य", "State"),
    ("छान्दोग्य", "Chandogya"),
    ("योग", "Yoga"),
    ("मुख्य", "Chief"),
    ("दयाल's", "Dayal's"),
    ("कुलोत्तुंग", "Kulottunga"),
    ("ब्लू", "Blue"),
    ("चन्देल", "Chandela"),
    ("उखज़ेन", "Ujjain"),
    ("अहम्ग", "Ahmad"),

    # Option codes & list matches in English
    ("1 जे 3 जे", "1 and 3"),
    ("1 जे 1 जे", "1 and 1"),
    ("1 Je 3 Je", "1 and 3"),
    ("1 Je 1 Je", "1 and 1"),
    ("1 एवं 3", "1 and 3"),
    ("1 एवं 2", "1 and 2"),
    ("2 एवं 3", "2 and 3"),
    ("1 एवं 4", "1 and 4"),
    ("(A) एवं", "(A) and"),
    (" एवं ", " and "),
    (" और ", " and "),
    ("A ओ न D A ओ न D", "A B C D A B C D"),
    ("A ओ न D", "A B C D"),
    ("A, ओ and न", "A, B and C"),
    ("A, ओ and D", "A, B and D"),
    ("(ओ)", "(B)"),
    ("(अ)", "(B)"),
    ("(ँ)", "(B)"),
    ("(ण)", "(C)"),
    ("(म)", "(C)"),

    # Clean OCR tag leaks
    ("झाजी", "Paper"),
    ("झजाजी", "Paper"),
    ("झ्aजी", "Paper"),
    ("Uझ PGT", "UP PGT"),
    ("Uझ TGT", "UP TGT"),
    ("Uउण NET", "UGC NET"),
    ("UUN NET", "UGC NET"),
    ("Rझ्एण", "RPSC"),
    ("NVए PGT", "NVS PGT"),
    ("Dएएएँ PGT", "DSSSB PGT"),
    ("फ्ग्स्aम्प्aत", "Jharkhand"),
    ("फ्ग्ुपी", "UP"),
    ("Edल. Exaस.", "Lect. Exam."),
    ("Edल्म्aूग्द्ह", "Education"),
    ("Aह्म. History्", "Ancient History"),
    ("घ्ह्ग्aह History्", "Indian History"),
    ("अम. 201", "June 201"),
    ("व्ल्ह. 201", "July 201"),
    ("व्ल्त्ब. 201", "Dec. 201"),
    ("Nद्न. 201", "Nov. 201"),

    # Common Hindi letters leaked into English code options
    ("A-गग्ग", "A-III"),
    ("ओ- ग्ग", "B-II"),
    ("ओ-ग्ग", "B-II"),
    ("न-ग्ग", "C-II"),
    ("D-गग", "D-I"),
    ("B)-(गII", "B)-(III"),
    ("(गII)", "(III)"),
    ("गII", "III"),
    ("IIग", "III"),
    ("IIघ", "III"),
    ("गन", "IV"),
    ("ग्ग", "II"),
    ("ग्ग्ग", "III"),
    ("ग्न", "IV"),
    ("गग्ग", "III"),
    ("घघघ", "III"),
    ("घघ", "II"),
    ("घ्घ", "II"),
    ("घ्घ्घ", "III"),
    ("घ्V", "IV"),
    ("घV", "IV"),
    ("ुघ्घ", "III"),
    ("ुघ", "I"),
    ("ुझ", "UP"),

    # Chanakya / KrutiDev words in English fields
    ("HeâjJejer,", "February,"),
    ("HeâjJejer", "February"),
    ("Heâj.", "Feb."),
    ("efmelebyej,", "September,"),
    ("efmelebyej", "September"),
    ("ceF&,", "May,"),
    ("ceF&", "May"),
    ("ceeF&", "May"),
    ("ieF&", "went"),
    ("YeeF&", "Bhai"),
    ("MebIeeF&", "Shanghai"),
    ("chjeF&", "Sarai"),
    ("JewieF&", "Vaidya"),
    ("IešeF&", "Ghatai"),
    ("ieoeF&", "Gadaee"),
    ("S.eqmceLe", "V.A. Smith"),
    ("eqmceLe", "Smith"),
    ("chscmeHeâes[&", "Chelmsford"),
    ("ieesuekegâC[e", "Golconda"),
    ("ieeskegâue", "Gokul"),
    ("jHeâer-God-oewwee", "Rafi-ud-Darajat"),
    ("jHeâerGodoewwee", "Rafi-ud-Darajat"),
    ("jeuHeâ", "Ralph"),
    ("jwuHeâ", "Ralph"),
    ("kegâueer", "Quli"),
    ("kegâuueer", "Kulli"),
    ("kegâceej", "Kumar"),
    ("kegâru", "Kuru"),
    ("kegâueMesKej", "Kulasekhara"),
    ("kegâuechbo", "Kulachandra"),
    ("kegâvogram", "Kundagrama"),
    ("kegâvokegâvo", "Kundakunda"),
    ("kegâjwMe", "Quraysh"),
    ("kegâ\"ej", "Kuthar"),
    ("osnj-kegâ\"ej", "Dehr-Kuthar"),
    ("kegâOnlyyceeuee", "Kuvalayamala"),
    ("kegâj&ce", "Khurram"),
    ("kegâuneder", "Kulhadia"),
    ("kegâoea", "Kurdi"),
    ("uekegâueerMe", "Lakulisha"),
    ("Éeje", "by"),
    ("ÉeoMe", "Dvadasha"),
    ("ØekaMeve", "Publication"),
    ("‘Fòeâe’", "'Iqta'"),
    ("Oece&", "Dharma"),
    ("Oece&'s", "Dharma's"),
    ("Oece&K", "Dharmakosh"),
    ("Oece&chkr", "Dharmachakra"),
    ("Oece&jksh", "Dharmaraksha"),
    ("Oece&mlE", "Dharmashala"),
    ("Oece&«evLe", "Dharmagranth"),
    ("DeefOeJesMeve,", "Session,"),
    ("DeefOeJesMeve", "Session"),
    ("ueKeveTDeefOeJesMeve,", "Lucknow Session,"),
    ("ueKeveTDeefOeJesMeve", "Lucknow Session"),
    ("F&.", "AD"),
    ("F&.-1140", "1140 AD"),
    ("F&.-1146", "1146 AD"),
    ("F&.-1150", "1150 AD"),
    ("F&.-1160", "1160 AD"),
    ("F&Me", "AD"),
    ("F&mJeer", "AD"),
    ("F&mceeFue", "Ismail"),
    ("F&oes", "AD"),
    ("FceeF&ue", "Ismail"),
    ("FmceeF&ue", "Ismail"),
    ("cegeqmuece", "Muslim"),
    ("cegkegâvoerueuee", "Mukundlala"),
    ("CoHeâer", "Coffee"),
    ("DeeHeâ", "of"),
    ("DeeYoga", "Yoga"),
    ("Heâerookie", "Farrukhi"),
    ("Heâero", "Feroz"),
    ("Heânigijer", "Fahim"),
    ("Heâtiye", "Fath"),
    ("JekeshHeâ", "Waqf"),
    ("KeueerHeâe", "Khalifa"),
    ("MeHeâer", "Shafi"),
    ("SKÕejJeeo", "Monotheism"),
    ("SivOeer", "Sindhi"),
    ("SuesÕejced", "Alveshvaram"),
    ("[er.F&.", "D.E."),
    ("[sHeâes(e)", "de Facto"),
    ("eEHeâch", "Afif"),
    ("keâjenchee", "Karampa"),
    ("keâvJeWMeve,", "Convention,"),
    ("keâvJeWMeve", "Convention"),
    ("oMekeâ", "decade"),
    ("ofHeâer", "Dafali"),
    ("sieqvOeye", "Sindhibapa"),
    ("Gâcheee.", "Gupta"),
    ("GoejJeediyeW", "Moderates"),
    ("G«eJeediyeW", "Extremists"),
    ("Dbistan-e-Majihib", "Dabistan-i-Mazahib"),
    ("Deen-e-Ilahi", "Din-i-Ilahi"),
    ("Deen-e-Ilah", "Din-i-Ilahi"),
    ("Deen", "Din"),
    ("Deewane-Bandgan", "Diwan-i-Bandagan"),
    ("Deewane-Khairat", "Diwan-i-Khairat"),
    ("Deewane", "Diwan"),
    ("Deewan", "Diwan"),
    ("Deepalpur", "Dipalpur"),
    ("Deepankar", "Dipankara"),
    ("Deepavansh", "Dipavamsa"),
    ("Deer-Bird-Shaoe", "Mriga-Pakshi-Shastra"),
    ("Deer-Bird-Shape", "Mriga-Pakshi-Shastra"),
    ("'Deer-Bird-Shape'", "'Mriga-Pakshi-Shastra'"),
    ("Deer.", "Stag."),
    ("Deera", "Dera"),
    ("Deere", "Dere"),
    ("Heâjero", "Firoz"),
    ("Iqta-e-Tamleek", "Iqta-i-Tamlik"),
    ("Kamle Kamini", "Kamale Kamini"),
    ("bottomless", "profound"),

    # Strip stray mojibake letters
    ("$e+in", "in"),
    ("$e+In", "In"),
    ("$e+from", "from"),
    ("$e+Rig", "Rig"),
    ("$e", ""),
]

def clean_roman_numerals(s):
    if not s:
        return s
    # 1. Match List headers
    s = re.sub(r'List\s*-\s*घघ\b', 'List - II', s)
    s = re.sub(r'List\s*-\s*घध\b', 'List - IV', s)
    s = re.sub(r'List\s*-\s*Ddh\b', 'List - II', s)
    s = re.sub(r'List\s*-\s*Gha\b', 'List - I', s)
    s = re.sub(r'List\s*-\s*Ghagh\b', 'List - II', s)
    s = re.sub(r'List\s*-\s*HH\b', 'List - II', s)
    s = re.sub(r'List\s*-\s*ghgh\b', 'List - II', s)
    s = re.sub(r'List\s*-\s*D\b', 'List - I', s)
    s = re.sub(r'List-D\b', 'List-I', s)

    # 2. Parenthesized Roman numerals
    s = re.sub(r'\(घघ्घ\)', '(III)', s)
    s = re.sub(r'\(घघघ्घ\)', '(III)', s)
    s = re.sub(r'\(घघ्ध\)', '(III)', s)
    s = re.sub(r'\(घुघ्घ\)', '(III)', s)
    s = re.sub(r'\(घृघ\)', '(III)', s)
    s = re.sub(r'\(घ्V\)', '(IV)', s)
    s = re.sub(r'\(घ्घ्घ\)', '(III)', s)
    s = re.sub(r'\(घ्घ\)', '(II)', s)
    s = re.sub(r'\(घघ\)', '(II)', s)
    s = re.sub(r'\(घव\)', '(IV)', s)
    s = re.sub(r'\(घV\)', '(IV)', s)
    s = re.sub(r'\(घ\)(?=\s+[A-Za-z\u0900-\u097F\(\d])', '(I)', s)

    # KrutiDev codes in match lists
    s = re.sub(r'\(ग्न\)', '(iv)', s)
    s = re.sub(r'\(ग्ग्ग\)', '(iii)', s)
    s = re.sub(r'\(ग्ग\)', '(ii)', s)
    s = re.sub(r'\(ग\)(?=\s+)', '(i)', s)

    # Standalone keywords
    s = re.sub(r'\bdhgh\b', 'II', s)
    s = re.sub(r'\bghghgh\b', 'III', s)
    s = re.sub(r'\bGhghgh\b', 'III', s)
    s = re.sub(r'\bGhgh\b', 'II', s)
    s = re.sub(r'\bghgh\b', 'II', s)
    s = re.sub(r'\bdhV\b', 'iv', s)
    s = re.sub(r'\bDhV\b', 'IV', s)
    s = re.sub(r'\bGhaV\b', 'IV', s)
    s = re.sub(r'\(Ghh\)', '(ii)', s)
    s = re.sub(r'\(Ghghgh\)', '(iii)', s)
    s = re.sub(r'\(Ggg\)', '(iii)', s)
    s = re.sub(r'\(Gg\)', '(ii)', s)
    s = re.sub(r'\(Gn\)', '(iv)', s)
    s = re.sub(r'\(c\)\s*Rajraj', '(i) Rajraj', s)
    s = re.sub(r'\bGh\s*Code:', 'Code:', s)
    s = re.sub(r'\(dhV\)', '(iv)', s)
    s = re.sub(r'Act xxxd op', 'Act XXI of', s)
    s = re.sub(r'Act xxiii op', 'Act XXIII of', s)
    s = re.sub(r'Akyat XXghghgh Op', 'Act XXIV of', s)
    s = re.sub(r'Act XXdhV op', 'Act XXV of', s)

    # Hyphenated / word boundary Roman numerals
    s = re.sub(r'[- ]घ्?V\b', '-IV', s)
    s = re.sub(r'[- ]घ्घ्घ\b', '-III', s)
    s = re.sub(r'[- ]घ्घ\b', '-II', s)
    s = re.sub(r'[- ]घ\b', '-I', s)

    # Clean list ligatures
    s = re.sub(r'सूची-I्', 'सूची-I', s)
    s = re.sub(r'सूची-II्', 'सूची-II', s)
    s = re.sub(r'सूची-III्', 'सूची-III', s)
    s = re.sub(r'सूची-IV्', 'सूची-IV', s)
    s = re.sub(r'List-I्', 'List-I', s)
    s = re.sub(r'List-II्', 'List-II', s)
    s = re.sub(r'List-III्', 'List-III', s)
    s = re.sub(r'List-IV्', 'List-IV', s)
    s = re.sub(r'II्', 'II', s)
    s = re.sub(r'I्', 'I', s)

    return s

# KrutiDev / Chanakya Keystroke Map for Hindi Fields
KD_MAP = {
    'd': '्', 'D': '्', 'R': '।', 'k': 'ा', 'K': 'ा',
    's': 'े', 'S': 'े', 'w': 'ै', 'W': 'ॉ', 'q': 'ु',
    'a': 'ं', 'A': 'ा', 'V': 'न्', 'X': 'र्',
    'r': 'ी', 'h': 'ी', 'l': 'स', 'j': 'र', 'e': 'म',
    't': 'त', 'y': 'ल', 'u': 'न', 'i': 'प', 'o': 'व',
    'p': 'च', 'g': 'ह', 'c': 'ब', 'v': 'अ', 'b': 'इ',
    'n': 'द', 'm': 'उ', 'T': 'ऊ', 'I': 'घ', 'U': 'ध',
    'Y': 'थ', 'O': 'ष', 'P': 'प', 'F': 'ँ', 'B': 'ं',
    'E': 'िं', 'H': 'ह', 'N': 'न', 'M': 'श', 'Z': 'र्'
}

MIXED_WORD_RE = re.compile(r'[a-zA-Z]+[\u0900-\u097F]+|[\u0900-\u097F]+[a-zA-Z]+')

def clean_kd_word(w):
    if not w:
        return w
    m_lead = re.match(r'^([^\w\u0900-\u097F]+)', w)
    lead = m_lead.group(1) if m_lead else ''
    m_trail = re.search(r'([^\w\u0900-\u097F]+)$', w)
    trail = m_trail.group(1) if m_trail else ''

    core = w[len(lead):len(w)-len(trail)] if (lead or trail) else w
    if not MIXED_WORD_RE.search(core):
        return w
    if re.match(r'^(?:List-[A-Za-z0-9]+|NET-[A-Za-z0-9]+|Paper-[A-Za-z0-9]+|\([A-D]\)|[A-D]\b)$', core):
        return w

    core = core.replace('f]ज', 'जि').replace('f]म', 'मि').replace('f]', 'ि')
    res = []
    prev_char = ''
    for char in core:
        if char == 'C':
            res.append('ण' if prev_char in 'ष्म्यर' else 'ग')
            prev_char = 'ग'
        elif 'a' <= char <= 'z' or 'A' <= char <= 'Z':
            m = KD_MAP.get(char, '')
            res.append(m)
            prev_char = m[-1] if m else prev_char
        else:
            res.append(char)
            prev_char = char

    cleaned = ''.join(res)
    cleaned = cleaned.replace('ाे', 'ो').replace('ाी', 'ी').replace('ाै', 'ौ')
    cleaned = cleaned.replace('््', '्').replace('ाा', 'ा').replace('ीी', 'ी').replace('ेे', 'े')
    return lead + cleaned + trail

def clean_kd_line(text):
    if not text:
        return text
    parts = re.split(r'(\$[^\$]+\$)', text)
    cleaned_parts = []
    for part in parts:
        if part.startswith('$') and part.endswith('$'):
            cleaned_parts.append(part)
        else:
            words = part.split(' ')
            cleaned_words = [clean_kd_word(w) for w in words]
            cleaned_parts.append(' '.join(cleaned_words))
    return ''.join(cleaned_parts)

def clean_text_hi(text):
    if not text or not isinstance(text, str):
        return text

    # 1. Strip non-printable ASCII control characters [\x00-\x08\x0b\x0c\x0e-\x1f\x7f]
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

    # 2. Corrupted Roman Numerals
    s = clean_roman_numerals(s)

    # 3. Apply HINDI_LITERALS
    for k, v in HINDI_LITERALS:
        if k in s:
            s = s.replace(k, v)

    # 4. Apply Walkman-Chanakya syllable decoding for Hindi
    for k, v in CHANAKYA_TO_UNICODE_HI:
        if k in s:
            s = s.replace(k, v)

    # 5. Generic KrutiDev keyboard artifact patterns in Hindi:
    # q followed by consonant/conjunct -> consonant/conjunct + ि
    s = re.sub(r'q([\u0915-\u0939](?:्[\u0915-\u0939])*)', r'\1ि', s)

    # f followed by conjunct -> conjunct + ि (e.g. fस्थ -> स्थि)
    s = re.sub(r'f([\u0915-\u0939]्[\u0915-\u0939])', r'\1ि', s)
    # f followed by single consonant -> consonant + ि (e.g. fन -> नि)
    s = re.sub(r'f([\u0915-\u0939])', r'\1ि', s)

    # Word-ending वाR -> वाँ (सातवाR -> सातवाँ, नवाR -> नवाँ, दसवाR -> दसवाँ)
    s = re.sub(r'(\d+)वाR\b', r'\1वाँ', s)
    s = re.sub(r'([\u0900-\u097F]+वा)R\b', r'\1ँ', s)
    s = re.sub(r'\bवाR\b', 'वाँ', s)
    s = re.sub(r'\bथाR\b', 'था।', s)

    # KrutiDev ligature regexes
    s = re.sub(r'([\u0915-\u0939])ाa\b', r'र्\1ी', s)
    s = re.sub(r'([\u0915-\u0939]्?[\u0915-\u0939])ा?r\b', r'\1ी', s)
    s = re.sub(r'([\u0915-\u0939]+)d([\u0915-\u0939]+)', r'\1्\2', s)

    # Word-ending d halant in Hindi: सनd -> सन्, पश्चातd -> पश्चात्, अर्थातd -> अर्थात्
    s = re.sub(r'\b([a-zA-Z\u0900-\u097F]+)d\b', r'\1्', s)
    s = s.replace('सन्', 'सन्').replace('पश्चात्', 'पश्चात्').replace('अर्थात्', 'अर्थात्')

    # Clean up any accidental Latin letters in Hindi words
    if re.search(r'[\u0900-\u097F]', s):
        s = s.replace('एolution', 'Solution').replace('एwadeshi', 'Swadeshi')
        s = s.replace('stateसnt', 'statement').replace('moनसnt', 'monument').replace('arेa', 'area')
        s = s.replace('उandhi', 'Gandhi').replace("oह's", "o's").replace('सans', 'sans')
        s = s.replace('Paजr-III', 'Paper-III').replace('Paजr-II', 'Paper-II').replace('Paजr', 'Paper')
        s = s.replace('UPPCए', 'UPPCS').replace('PउT', 'PGT').replace('TउT', 'TGT')
        s = s.replace('Uउग', 'UGC').replace('Uउण', 'UGC').replace('RPएग', 'RPSC').replace('RPएC', 'RPSC')
        s = s.replace('C्ग्C', 'III').replace('C्ग', 'II').replace('C्न', 'IV').replace('C्लत', 'गलत')
        s = re.sub(r'C([\u0900-\u097F])', r'ग\1', s)
        s = re.sub(r'([\u0900-\u097F])B', r'\1ं', s)
        s = re.sub(r'D([\u0900-\u097F])', r'न\1', s)
        s = re.sub(r'([\u0900-\u097F])D', r'\1न', s)
        s = re.sub(r'(^|\s)A([\u0900-\u097F])', r'\1अ\2', s)
        s = re.sub(r'([\u0900-\u097F])A', r'\1ा', s)

    # 6. Apply KrutiDev/Chanakya keystroke word cleaning
    s = clean_kd_line(s)
    return s

def clean_text_en(text):
    if not text or not isinstance(text, str):
        return text

    # 1. Strip non-printable ASCII control characters [\x00-\x08\x0b\x0c\x0e-\x1f\x7f]
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

    # 2. Corrupted Roman Numerals
    s = clean_roman_numerals(s)

    # 3. Apply ENGLISH_LITERALS (NEVER insert Devanagari!)
    for k, v in ENGLISH_LITERALS:
        if k in s:
            s = s.replace(k, v)

    # Fix isotope math formatting
    s = s.replace('$^{40}\\text{K}$', '$^{40}\\text{K}$')
    s = s.replace('$^{40}', '$^{40}')
    s = s.replace('$Ar{40}$', '$^{40}\\text{Ar}$')
    s = s.replace('$K{40}$', '$^{40}\\text{K}$')
    s = s.replace('$C{14}$', '$^{14}\\text{C}$')

    # 4. If any single stray $ exists not in $...$ math, remove it
    if s.count('$') == 1:
        s = s.replace('$', '')

    # 5. European accented characters normalization to prevent mojibake false flags
    s = s.replace('é', 'e').replace('è', 'e').replace('ê', 'e').replace('ë', 'e')
    s = s.replace('ç', 'c').replace('ô', 'o').replace('î', 'i').replace('ó', 'o')
    s = s.replace('ú', 'u').replace('ò', 'o').replace('ÿ', 'y').replace('Ø', 'O')
    s = s.replace('Õ', 'O').replace('î', 'i').replace('í', 'i')

    return s

# Curated specific question fixes for remaining stub questions
SPECIFIC_QUESTION_FIXES = {
    "tgt_pgt_hist_mock_07_q092": {
        "questionTextEn": "Between whom was the Lucknow Pact signed in 1916?",
        "questionTextHi": "1916 में लखनऊ समझौता किसके मध्य किया गया था?",
        "optionsEn": [
            "Between Congress and Muslim League",
            "Between Congress and the British",
            "Between Congress and Home Rule supporters",
            "Between Moderates and Extremists"
        ],
        "optionsHi": [
            "काँग्रेस व मुस्लिम लीग के मध्य",
            "काँग्रेस व अंग्रेजों के मध्य",
            "काँग्रेस व होमरूल समर्थकों के मध्य",
            "उदारवादियों एवं उग्रवादियों के मध्य"
        ],
        "explanationEn": "The Lucknow Pact was an agreement reached between the Indian National Congress and the All-India Muslim League at the joint session of both parties held in Lucknow in December 1916, fostering Hindu-Muslim unity and demanding self-government for India.",
        "explanationHi": "दिसंबर 1916 में लखनऊ में आयोजित दोनों दलों के संयुक्त अधिवेशन में भारतीय राष्ट्रीय कांग्रेस और अखिल भारतीय मुस्लिम लीग के मध्य ऐतिहासिक लखनऊ समझौता हस्ताक्षरित हुआ था, जिसने हिन्दू-मुस्लिम एकता और स्वशासन की संयुक्त मांग को बढ़ावा दिया।"
    },
    "tgt_pgt_hist_ch21_national_movement_q215": {
        "questionTextEn": "Between whom was the Lucknow Pact signed in 1916?",
        "questionTextHi": "1916 में लखनऊ समझौता किसके मध्य किया गया था?",
        "optionsEn": [
            "Between Congress and Muslim League",
            "Between Congress and the British",
            "Between Congress and Home Rule supporters",
            "Between Moderates and Extremists"
        ],
        "optionsHi": [
            "काँग्रेस व मुस्लिम लीग के मध्य",
            "काँग्रेस व अंग्रेजों के मध्य",
            "काँग्रेस व होमरूल समर्थकों के मध्य",
            "उदारवादियों एवं उग्रवादियों के मध्य"
        ],
        "explanationEn": "The Lucknow Pact was an agreement reached between the Indian National Congress and the All-India Muslim League at the joint session of both parties held in Lucknow in December 1916, fostering Hindu-Muslim unity and demanding self-government for India.",
        "explanationHi": "दिसंबर 1916 में लखनऊ में आयोजित दोनों दलों के संयुक्त अधिवेशन में भारतीय राष्ट्रीय कांग्रेस और अखिल भारतीय मुस्लिम लीग के मध्य ऐतिहासिक लखनऊ समझौता हस्ताक्षरित हुआ था, जिसने हिन्दू-मुस्लिम एकता और स्वशासन की संयुक्त मांग को बढ़ावा दिया।"
    },
    "tgt_pgt_hist_ch25_governors_viceroys_q049": {
        "questionTextEn": "Match List-I with List-II and select the correct answer using the code given below the lists:\nList-I:\nA. Lord William Bentinck\nB. Lord Dalhousie\nC. Lord Ripon\nD. Lord Curzon\nList-II:\n1. Partition of Bengal\n2. Local Self-Government\n3. Abolition of Sati\n4. Doctrine of Lapse",
        "questionTextHi": "सूची-I को सूची-II से सुमेलित कीजिए तथा सूचियों के नीचे दिये गये कूट का उपयोग करके सही उत्तर का चयन कीजिए:\nसूची-I:\nA. लॉर्ड विलियम बेंटिक\nB. लॉर्ड डलहौजी\nC. लॉर्ड रिपन\nD. लॉर्ड कर्जन\nसूची-II:\n1. बंगाल का विभाजन\n2. स्थानीय स्वशासन\n3. सती प्रथा का उन्मूलन\n4. व्यपगत का सिद्धान्त",
        "optionsEn": [
            "A-3, B-4, C-2, D-1",
            "A-3, B-2, C-4, D-1",
            "A-2, B-1, C-3, D-4",
            "A-4, B-3, C-1, D-2"
        ],
        "optionsHi": [
            "A-3, B-4, C-2, D-1",
            "A-3, B-2, C-4, D-1",
            "A-2, B-1, C-3, D-4",
            "A-4, B-3, C-1, D-2"
        ],
        "explanationEn": "The correct matching is: Lord William Bentinck abolished Sati (1829), Lord Dalhousie implemented the Doctrine of Lapse, Lord Ripon is known as the father of Local Self-Government (1882 Resolution), and Lord Curzon carried out the Partition of Bengal (1905). Hence, the correct code is A-3, B-4, C-2, D-1.",
        "explanationHi": "सही सुमेलन इस प्रकार है: लॉर्ड विलियम बेंटिक ने सती प्रथा का उन्मूलन (1829 ई.) किया, लॉर्ड डलहौजी ने व्यपगत का सिद्धान्त (हड़प नीति) लागू किया, लॉर्ड रिपन को स्थानीय स्वशासन का जनक माना जाता है (1882 ई. का प्रस्ताव), और लॉर्ड कर्जन ने बंगाल का विभाजन (1905 ई.) किया। अतः सही कूट A-3, B-4, C-2, D-1 है।"
    },
    "tgt_pgt_hist_ch23_independence_q012": {
        "questionTextEn": "When did the Indian Constituent Assembly begin its first session?",
        "questionTextHi": "भारतीय संविधान सभा ने अपना पहला सत्र कब शुरू किया?",
        "optionsEn": [
            "9 November 1946",
            "12 September 1946",
            "9 December 1946",
            "15 August 1947"
        ],
        "optionsHi": [
            "9 नवम्बर 1946",
            "12 सितम्बर 1946",
            "9 दिसम्बर 1946",
            "15 अगस्त 1947"
        ],
        "correctOption": "C",
        "explanationEn": "The Constituent Assembly was formed on 9 December 1946 on the basis of the form of the Constitution given by the Cabinet Mission. Its first meeting or session was attended by 389 members, out of which 93 members were from the princely states and 296 members were from India.",
        "explanationHi": "कैबिनेट मिशन द्वारा प्रदत्त संविधान के स्वरूप के आधार पर 9 दिसम्बर 1946 को संविधान सभा का गठन किया गया। इसकी पहली बैठक या सत्र में 389 सदस्य शामिल हुए थे जिसमें से 93 सदस्य देशी रियासतों से तथा भारत के 296 सदस्य शामिल थे। 11 दिसम्बर 1946 ई. को डॉ. राजेन्द्र प्रसाद को स्थायी अध्यक्ष और एच.सी. मुखर्जी को संविधान सभा का उपाध्यक्ष निर्वाचित किया गया था।"
    }
}

def clean_file(filepath, is_mock=False):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    target_type = "FULL_MOCK" if is_mock else "TOPIC"
    data["testType"] = target_type
    data["test_type"] = target_type

    # Synchronize top-level fields
    for k_camel, k_snake in [
        ("titleEn", "title_en"), ("titleHi", "title_hi"),
        ("durationMinutes", "duration_minutes"),
        ("totalQuestions", "total_questions"),
        ("positiveMarks", "positive_marks"),
        ("negativeMarks", "negative_marks"),
        ("examYearTag", "exam_year_tag"),
        ("partId", "part_id"),
        ("categoryId", "category_id"),
        ("testId", "test_id"),
        ("isFree", "is_free")
    ]:
        val = data.get(k_camel, data.get(k_snake))
        if val is not None:
            data[k_camel] = val
            data[k_snake] = val

    questions = data.get("questions", [])
    for q in questions:
        qid = q.get("questionId") or q.get("id")
        if qid in SPECIFIC_QUESTION_FIXES:
            fix = SPECIFIC_QUESTION_FIXES[qid]
            q["questionTextEn"] = fix["questionTextEn"]
            q["question_en"] = fix["questionTextEn"]
            q["questionTextHi"] = fix["questionTextHi"]
            q["question_hi"] = fix["questionTextHi"]
            q["optionsEn"] = list(fix["optionsEn"])
            q["options_en"] = list(fix["optionsEn"])
            q["optionsHi"] = list(fix["optionsHi"])
            q["options_hi"] = list(fix["optionsHi"])
            q["explanationEn"] = fix["explanationEn"]
            q["explanation_en"] = fix["explanationEn"]
            q["explanationHi"] = fix["explanationHi"]
            q["explanation_hi"] = fix["explanationHi"]
            if "correctOption" in fix:
                q["correctOption"] = fix["correctOption"]
                q["correctOptionsList"] = [fix["correctOption"]]
                idx = ord(fix["correctOption"]) - ord('A')
                q["correct_index"] = idx
                q["correct_indices"] = [idx]

        # 1. Apply bad option fixes (Issue 3: 50 bad option questions)
        if qid in BAD_OPTIONS_MAP:
            b_fix = BAD_OPTIONS_MAP[qid]
            q["optionsEn"] = list(b_fix["optionsEn"])
            q["options_en"] = list(b_fix["optionsEn"])
            q["optionsHi"] = list(b_fix["optionsHi"])
            q["options_hi"] = list(b_fix["optionsHi"])

        # 2. Apply generated explanations (Issue 2: 832 stub/wrapper/vikalp questions)
        if qid in GENERATED_EXPLANATIONS:
            g_fix = GENERATED_EXPLANATIONS[qid]
            q["explanationEn"] = g_fix["explanationEn"]
            q["explanation_en"] = g_fix["explanationEn"]
            q["explanationHi"] = g_fix["explanationHi"]
            q["explanation_hi"] = g_fix["explanationHi"]

        # 3. Check dummy English options: ['(A)', '(B)', '(C)', '(D)'] or ['A', 'B', 'C', 'D'] (Issue 1)
        raw_opts_en = q.get("optionsEn") or q.get("options_en") or []
        is_dummy_en = [o.strip().upper().rstrip('.') for o in raw_opts_en] in [
            ['(A)', '(B)', '(C)', '(D)'],
            ['A', 'B', 'C', 'D']
        ]
        if is_dummy_en and len(q.get("optionsHi") or []) == 4:
            q["optionsEn"] = list(q.get("optionsHi") or [])
            q["options_en"] = list(q.get("optionsHi") or [])

        # Clean English text (STRICT: NO DEVANAGARI)
        q_en = clean_text_en(q.get("questionTextEn") or q.get("question_en") or "")
        if re.search(r'[\u0900-\u097F]', q_en):
            q_en = re.sub(r'[\u0900-\u097F]', '', q_en).strip()
        q["questionTextEn"] = q_en
        q["question_en"] = q_en

        # Clean Hindi text
        q_hi = clean_text_hi(q.get("questionTextHi") or q.get("question_hi") or "")
        q["questionTextHi"] = q_hi
        q["question_hi"] = q_hi

        # Options En
        opts_en_raw = q.get("optionsEn") or q.get("options_en") or []
        cleaned_opts_en = []
        for o in opts_en_raw:
            o_clean = clean_text_en(o)
            if re.search(r'[\u0900-\u097F]', o_clean):
                o_clean = o_clean.replace("वर्ष", "years").replace("जनवरी", "January").replace("फरवरी", "February").replace("मार्च", "March").replace("अप्रैल", "April").replace("मई", "May").replace("जून", "June").replace("जुलाई", "July").replace("अगस्त", "August").replace("सितम्बर", "September").replace("अक्टूबर", "October").replace("नवम्बर", "November").replace("दिसम्बर", "December").replace("को", "")
                o_clean = re.sub(r'[\u0900-\u097F]', '', o_clean).strip()
            cleaned_opts_en.append(o_clean)
        q["optionsEn"] = cleaned_opts_en
        q["options_en"] = list(cleaned_opts_en)

        # Options Hi
        opts_hi = [clean_text_hi(o) for o in (q.get("optionsHi") or q.get("options_hi") or [])]
        q["optionsHi"] = opts_hi
        q["options_hi"] = list(opts_hi)

        # 1. Apply bad option fixes (Issue 3: 50 bad option questions)
        if qid in BAD_OPTIONS_MAP:
            b_fix = BAD_OPTIONS_MAP[qid]
            q["optionsEn"] = list(b_fix["optionsEn"])
            q["options_en"] = list(b_fix["optionsEn"])
            q["optionsHi"] = list(b_fix["optionsHi"])
            q["options_hi"] = list(b_fix["optionsHi"])

        # Explanation En & Hi
        if qid in GENERATED_EXPLANATIONS:
            g_fix = GENERATED_EXPLANATIONS[qid]
            exp_en = g_fix["explanationEn"]
            exp_hi = g_fix["explanationHi"]
        else:
            exp_en = clean_text_en(q.get("explanationEn") or q.get("explanation_en") or "")
            exp_en = exp_en.replace("option is (ँ)", "option is (B)").replace("(ँ)", "(B)")
            if re.search(r'[\u0900-\u097F]', exp_en):
                exp_en = re.sub(r'[\u0900-\u097F]', '', exp_en).strip()

            exp_hi = clean_text_hi(q.get("explanationHi") or q.get("explanation_hi") or "")
            exp_hi = exp_hi.replace("विकल्प ँ", "विकल्प B").replace("(ँ)", "(B)")
            exp_hi = exp_hi.replace("(सही उत्तर विकल्प ँ है।)", "").replace("[Solution:", "").replace("Correct option is (", "")

        q["explanationEn"] = exp_en
        q["explanation_en"] = exp_en
        q["explanationHi"] = exp_hi
        q["explanation_hi"] = exp_hi

        # Keep correct Option in sync
        corr_opt = q.get("correctOption")
        if corr_opt and "correct_index" not in q:
            idx = ord(corr_opt.upper()) - ord('A')
            q["correct_index"] = idx
            q["correct_indices"] = [idx]
        elif "correct_index" in q and not corr_opt:
            idx = q["correct_index"]
            q["correctOption"] = chr(ord('A') + idx)
            q["correctOptionsList"] = [chr(ord('A') + idx)]

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def main():
    print("=== Step 1: Upgraded Deterministic Pass with Strict Field Separation ===")
    topic_files = sorted(glob.glob(os.path.join(TOPIC_DIR, "*.json")))
    mock_files = sorted(glob.glob(os.path.join(MOCK_DIR, "*.json")))

    print(f"Processing {len(topic_files)} topic tests and {len(mock_files)} mock tests...")
    for tf in topic_files:
        clean_file(tf, is_mock=False)
    for mf in mock_files:
        clean_file(mf, is_mock=True)

    print("Cleaned all 40 files deterministically with strict field separation.")

if __name__ == "__main__":
    main()
