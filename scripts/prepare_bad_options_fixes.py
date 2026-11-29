import json
import re

# Load the 50 bad option questions
with open('scripts/bad_options_46.json', 'r', encoding='utf-8') as f:
    qs = json.load(f)

# Define clean options and clean question text for each of the 50 questions
CLEAN_OPTIONS_MAP = {
    # 1. Dharmashastra texts
    "tgt_pgt_hist_ch04_jain_buddha_mahajanapada_q073": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "1, 2, 3 और टीकाएँ (उपर्युक्त सभी)"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "All of the above (1, 2, 3 and commentaries)"]
    },
    # 2. Oldest Ajanta paintings
    "tgt_pgt_hist_ch04_jain_buddha_mahajanapada_q154": {
        "optionsHi": ["गुफा संख्या 1 एवं 2", "गुफा संख्या 9 एवं 10", "गुफा संख्या 16 एवं 17", "गुफा संख्या 19 एवं 26"],
        "optionsEn": ["Caves No. 1 and 2", "Caves No. 9 and 10", "Caves No. 16 and 17", "Caves No. 19 and 26"]
    },
    # 3. Dying Princess cave
    "tgt_pgt_hist_ch04_jain_buddha_mahajanapada_q190": {
        "optionsHi": ["गुफा संख्या 1", "गुफा संख्या 9", "गुफा संख्या 10", "गुफा संख्या 16"],
        "optionsEn": ["Cave No. 1", "Cave No. 9", "Cave No. 10", "Cave No. 16"]
    },
    # 4. Shaiva sect
    "tgt_pgt_hist_ch04_jain_buddha_mahajanapada_q304": {
        "optionsHi": ["1, 3 और 4", "2, 3 और 4", "1, 2 और 4", "1, 2, 3 और 4"],
        "optionsEn": ["1, 3 and 4", "2, 3 and 4", "1, 2 and 4", "1, 2, 3 and 4"]
    },
    # 5. Chronological inscriptions
    "tgt_pgt_hist_ch04_jain_buddha_mahajanapada_q330": {
        "optionsHi": ["(1), (2), (3), (4)", "(2), (1), (3), (4)", "(2), (3), (1), (4)", "(1), (3), (2), (4)"],
        "optionsEn": ["(1), (2), (3), (4)", "(2), (1), (3), (4)", "(2), (3), (1), (4)", "(1), (3), (2), (4)"]
    },
    # 6. Divorce allowed in texts
    "tgt_pgt_hist_ch05_mauryan_post_mauryan_q006": {
        "optionsHi": ["केवल (1)", "केवल (2)", "केवल (1) और (2)", "केवल (1) और (3)"],
        "optionsEn": ["Only (1)", "Only (2)", "Only (1) and (2)", "Only (1) and (3)"]
    },
    # 7. Ashoka declared Upasaka
    "tgt_pgt_hist_ch05_mauryan_post_mauryan_q059": {
        "optionsHi": ["वृहत शिलालेख (Major Rock Edict)", "लुम्बिनी अभिलेख (Lumbini Inscription)", "लघु शिलालेख (Minor Rock Edict)", "भाब्रू शिलालेख (Bhabru Edict)"],
        "optionsEn": ["Major Rock Edict", "Lumbini Inscription", "Minor Rock Edict", "Bhabru Edict"]
    },
    # 8. Kanishka Kaisarus inscription
    "tgt_pgt_hist_ch05_mauryan_post_mauryan_q356": {
        "optionsHi": ["कनिष्क-II का आरा पाषाण लेख, वर्ष 41", "कनिष्क-I का मथुरा मूर्ति पीठिका अभिलेख", "हुविष्क का मथुरा अभिलेख", "वासुदेव का मथुरा मूर्ति पीठिका अभिलेख"],
        "optionsEn": ["Ara stone inscription of Kanishka II, year 41", "Mathura statue pedestal inscription of Kanishka I", "Mathura inscription of Huvishka", "Mathura statue pedestal inscription of Vasudeva"]
    },
    # 9. Gold and silver exchange rate Nahapana
    "tgt_pgt_hist_ch05_mauryan_post_mauryan_q367": {
        "optionsHi": ["1 : 10", "1 : 20", "1 : 28", "1 : 35"],
        "optionsEn": ["1 : 10", "1 : 20", "1 : 28", "1 : 35"]
    },
    # 10. Gupta matrimonial relations
    "tgt_pgt_hist_ch06_gupta_post_gupta_q091": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "उपर्युक्त सभी (1, 2, 3 और 4)"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "All of the above (1, 2, 3 and 4)"]
    },
    # 11. Chola fall southern state
    "tgt_pgt_hist_ch07_chola_period_q079": {
        "optionsHi": ["केवल 1", "केवल 2", "1 और 2", "उपर्युक्त सभी"],
        "optionsEn": ["Only 1", "Only 2", "1 and 2", "All of the above"]
    },
    # 12. Tripartite conflict
    "tgt_pgt_hist_ch09_ancient_misc_q032": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "केवल 1 और 3", "1, 2 और 3"],
        "optionsEn": ["Only 1 and 2", "Only 2 and 3", "Only 1 and 3", "1, 2 and 3"]
    },
    # 13. North to south historical places
    "tgt_pgt_hist_ch09_ancient_misc_q049": {
        "optionsHi": ["(A), (B), (C), (D)", "(B), (A), (D), (C)", "(A), (B), (D), (C)", "(A), (D), (C), (B)"],
        "optionsEn": ["(A), (B), (C), (D)", "(B), (A), (D), (C)", "(A), (B), (D), (C)", "(A), (D), (C), (B)"]
    },
    # 14. Pallava architecture statements
    "tgt_pgt_hist_ch09_ancient_misc_q122": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "केवल 1"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "1 only"]
    },
    # 15. Sanskrit poets Mahabharata theme
    "tgt_pgt_hist_ch09_ancient_misc_q126": {
        "optionsHi": ["1, 2 और 3", "1, 3 और 4", "2, 3 और 4", "1, 2, 3 और 4"],
        "optionsEn": ["1, 2 and 3", "1, 3 and 4", "2, 3 and 4", "1, 2, 3 and 4"]
    },
    # 16. Regional organizations
    "tgt_pgt_hist_ch09_ancient_misc_q206": {
        "optionsHi": ["(ii) और (iv)", "(iii) और (iv)", "(i) और (iii)", "(i) और (ii)"],
        "optionsEn": ["(ii) and (iv)", "(iii) and (iv)", "(i) and (iii)", "(i) and (ii)"]
    },
    # 17. Chronological order kings
    "tgt_pgt_hist_ch09_ancient_misc_q254": {
        "optionsHi": ["(1), (2), (3), (4)", "(2), (1), (4), (3)", "(3), (2), (1), (4)", "(4), (3), (2), (1)"],
        "optionsEn": ["(1), (2), (3), (4)", "(2), (1), (4), (3)", "(3), (2), (1), (4)", "(4), (3), (2), (1)"]
    },
    # 18. Match List
    "tgt_pgt_hist_ch09_ancient_misc_q328": {
        "optionsHi": ["1, 4, 2, 3", "2, 1, 3, 4", "3, 2, 4, 1", "4, 3, 1, 2"],
        "optionsEn": ["1, 4, 2, 3", "2, 1, 3, 4", "3, 2, 4, 1", "4, 3, 1, 2"]
    },
    # 19. Ziauddin Barani statements
    "tgt_pgt_hist_ch10_delhi_sultanate_q058": {
        "optionsHi": ["1 और 2", "केवल 1 और 3", "केवल 2 और 3", "1, 2 और 3"],
        "optionsEn": ["1 and 2", "Only 1 and 3", "Only 2 and 3", "1, 2 and 3"]
    },
    # 20. Takavi questions
    "tgt_pgt_hist_ch10_delhi_sultanate_q195": {
        "optionsHi": ["केवल (i), (ii) और (iii)", "केवल (i) और (iii)", "(i), (ii), (iii), (iv)", "केवल (ii) और (iv)"],
        "optionsEn": ["Only (i), (ii) and (iii)", "Only (i) and (iii)", "(i), (ii), (iii), (iv)", "Only (ii) and (iv)"]
    },
    # 21. Mughal shipbuilding centers
    "tgt_pgt_hist_ch11_mughal_empire_q122": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "1, 2, 3 और 4"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "All of the above (1, 2, 3 and 4)"]
    },
    # 22. Three French travelers 1664
    "tgt_pgt_hist_ch11_mughal_empire_q442": {
        "optionsHi": ["1, 2 और 4", "1, 3 और 4", "1, 2 और 3", "2, 3 और 4"],
        "optionsEn": ["1, 2 and 4", "1, 3 and 4", "1, 2 and 3", "2, 3 and 4"]
    },
    # 23. Vijayanagara temples
    "tgt_pgt_hist_ch12_bahmani_vijayanagara_maratha_q049": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "उपर्युक्त सभी (1, 2, 3 और 4)"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "All of the above (1, 2, 3 and 4)"]
    },
    # 24. Tombs chronological order
    "tgt_pgt_hist_ch13_medieval_culture_q488": {
        "optionsHi": ["(1), (2), (3), (4)", "(2), (1), (4), (3)", "(3), (1), (4), (2)", "(4), (3), (2), (1)"],
        "optionsEn": ["(1), (2), (3), (4)", "(2), (1), (4), (3)", "(3), (1), (4), (2)", "(4), (3), (2), (1)"]
    },
    # 25. Vasco da Gama Calicut
    "tgt_pgt_hist_ch16_east_india_company_q133": {
        "optionsHi": ["22 अप्रैल 1498", "20 मार्च 1498", "17 मई 1498", "22 जून 1498"],
        "optionsEn": ["22 April 1498", "20 March 1498", "17 May 1498", "22 June 1498"]
    },
    # 26. Treaty of Alinagar
    "tgt_pgt_hist_ch16_east_india_company_q210": {
        "optionsHi": ["9 जनवरी 1757", "23 मार्च 1757", "9 फरवरी 1757", "23 जून 1757"],
        "optionsEn": ["9 January 1757", "23 March 1757", "9 February 1757", "23 June 1757"]
    },
    # 27. ICS recruitment examination
    "tgt_pgt_hist_ch18_modern_education_constitution_q001": {
        "optionsHi": ["भारतीय परिषद अधिनियम 1861", "भारतीय परिषद अधिनियम 1892", "मार्ले-मिंटो सुधार 1909", "भारत सरकार अधिनियम 1919"],
        "optionsEn": ["Indian Councils Act, 1861", "Indian Councils Act, 1892", "Morley-Minto Reforms, 1909", "Government of India Act, 1919"]
    },
    # 28. Christian missionaries
    "tgt_pgt_hist_ch18_modern_education_constitution_q019": {
        "optionsHi": ["चार्टर एक्ट 1793", "चार्टर एक्ट 1833", "चार्टर एक्ट 1813", "चार्टर एक्ट 1853"],
        "optionsEn": ["Charter Act, 1793", "Charter Act, 1833", "Charter Act, 1813", "Charter Act, 1853"]
    },
    # 29. Governor General of Bengal to India
    "tgt_pgt_hist_ch18_modern_education_constitution_q054": {
        "optionsHi": ["रेग्युलेटिंग एक्ट 1773", "पिट्स इंडिया एक्ट 1784", "चार्टर एक्ट 1833", "चार्टर एक्ट 1853"],
        "optionsEn": ["Regulating Act, 1773", "Pitt's India Act, 1784", "Charter Act, 1833", "Charter Act, 1853"]
    },
    # 30. Ordinances Governor General
    "tgt_pgt_hist_ch18_modern_education_constitution_q121": {
        "optionsHi": ["चार्टर एक्ट 1833", "भारतीय परिषद अधिनियम 1861", "भारतीय परिषद अधिनियम 1892", "भारतीय परिषद अधिनियम 1909"],
        "optionsEn": ["Charter Act, 1833", "Indian Councils Act, 1861", "Indian Councils Act, 1892", "Indian Councils Act, 1909"]
    },
    # 31. Education department
    "tgt_pgt_hist_ch18_modern_education_constitution_q147": {
        "optionsHi": ["चार्टर एक्ट 1813", "चार्टर एक्ट 1833", "बेंटिक का प्रस्ताव 1835", "वुड्स डिस्पैच 1854"],
        "optionsEn": ["Charter Act, 1813", "Charter Act, 1833", "Bentinck's Resolution, 1835", "Wood's Despatch, 1854"]
    },
    # 32. Clause against discrimination
    "tgt_pgt_hist_ch18_modern_education_constitution_q154": {
        "optionsHi": ["1833 के चार्टर एक्ट की धारा 19", "1833 के चार्टर एक्ट की धारा 27", "1833 के चार्टर एक्ट की धारा 87", "1833 के चार्टर एक्ट की धारा 67"],
        "optionsEn": ["Section 19 of Charter Act of 1833", "Section 27 of Charter Act of 1833", "Section 87 of Charter Act of 1833", "Section 67 of Charter Act of 1833"]
    },
    # 33. Board of Control established
    "tgt_pgt_hist_ch18_modern_education_constitution_q174": {
        "optionsHi": ["रेग्युलेटिंग एक्ट 1773", "पिट्स इंडिया एक्ट 1784", "चार्टर एक्ट 1793", "चार्टर एक्ट 1813"],
        "optionsEn": ["Regulating Act, 1773", "Pitt's India Act, 1784", "Charter Act, 1793", "Charter Act, 1813"]
    },
    # 34. Ramakrishna Mission
    "tgt_pgt_hist_ch20_19th_century_renaissance_q040": {
        "optionsHi": ["1 मई 1897", "15 मई 1897", "1 मई 1893", "5 मई 1898"],
        "optionsEn": ["1 May 1897", "15 May 1897", "1 May 1893", "5 May 1898"]
    },
    # 35. Swaraj Dadabhai Naoroji
    "tgt_pgt_hist_ch21_national_movement_q066": {
        "optionsHi": ["बनारस सत्र 1905", "कलकत्ता सत्र 1906", "लाहौर सत्र 1909", "बॉम्बे सत्र 1904"],
        "optionsEn": ["Banaras Session, 1905", "Calcutta Session, 1906", "Lahore Session, 1909", "Bombay Session, 1904"]
    },
    # 36. Civil Disobedience Movement
    "tgt_pgt_hist_ch21_national_movement_q087": {
        "optionsHi": ["मार्च 1930", "मई 1930", "जनवरी 1930", "अगस्त 1930"],
        "optionsEn": ["March 1930", "May 1930", "January 1930", "August 1930"]
    },
    # 37. Nehru tricolor Ravi
    "tgt_pgt_hist_ch21_national_movement_q331": {
        "optionsHi": ["26 जनवरी 1930", "31 दिसम्बर 1930", "26 जनवरी 1929", "31 दिसम्बर 1929"],
        "optionsEn": ["26 January 1930", "31 December 1930", "26 January 1929", "31 December 1929"]
    },
    # 38. First Independence Day Purna Swaraj
    "tgt_pgt_hist_ch21_national_movement_q465": {
        "optionsHi": ["26 जनवरी 1930", "15 अगस्त 1947", "26 नवम्बर 1949", "26 जनवरी 1950"],
        "optionsEn": ["26 January 1930", "15 August 1947", "26 November 1949", "26 January 1950"]
    },
    # 39. AITUC formed
    "tgt_pgt_hist_ch21_national_movement_q532": {
        "optionsHi": ["31 अक्टूबर 1920", "31 अक्टूबर 1929", "21 अक्टूबर 1920", "21 अक्टूबर 1925"],
        "optionsEn": ["31 October 1920", "31 October 1929", "21 October 1920", "21 October 1925"]
    },
    # 40. Bhagat Singh Sukhdev Rajguru hanged
    "tgt_pgt_hist_ch21_national_movement_q542": {
        "optionsHi": ["23 अप्रैल 1931", "23 फरवरी 1931", "23 मार्च 1931", "23 मई 1931"],
        "optionsEn": ["23 April 1931", "23 February 1931", "23 March 1931", "23 May 1931"]
    },
    # 41. Constitution came into force
    "tgt_pgt_hist_ch24_post_independence_q018": {
        "optionsHi": ["26 जनवरी 1950", "15 अगस्त 1947", "26 नवम्बर 1949", "30 जनवरी 1948"],
        "optionsEn": ["26 January 1950", "15 August 1947", "26 November 1949", "30 January 1948"]
    },
    # 42. Constituent Assembly established
    "tgt_pgt_hist_ch24_post_independence_q029": {
        "optionsHi": ["10 जून 1946", "26 नवम्बर 1949", "26 दिसम्बर 1946", "9 दिसम्बर 1946"],
        "optionsEn": ["10 June 1946", "26 November 1949", "26 December 1946", "9 December 1946"]
    },
    # 43. Ghadar published
    "tgt_pgt_hist_ch27_revolutionary_q006": {
        "optionsHi": ["1 नवम्बर 1913", "1 दिसम्बर 1913", "1 नवम्बर 1914", "21 फरवरी 1915"],
        "optionsEn": ["1 November 1913", "1 December 1913", "1 November 1914", "21 February 1915"]
    },
    # 44. Mandate system League of Nations
    "tgt_pgt_hist_ch30_world_history_q058": {
        "optionsHi": ["अनुच्छेद 12", "अनुच्छेद 22", "अनुच्छेद 32", "अनुच्छेद 42"],
        "optionsEn": ["Article 12", "Article 22", "Article 32", "Article 42"]
    },
    # 45. Black Thursday
    "tgt_pgt_hist_ch30_world_history_q061": {
        "optionsHi": ["24 अक्टूबर 1929", "21 सितम्बर 1929", "29 अक्टूबर 1929", "20 जून 1930"],
        "optionsEn": ["24 October 1929", "21 September 1929", "29 October 1929", "20 June 1930"]
    },
    # 46. Mao Long March
    "tgt_pgt_hist_ch30_world_history_q233": {
        "optionsHi": ["2 अक्टूबर 1934", "10 अक्टूबर 1934", "16 अक्टूबर 1934", "20 नवम्बर 1934"],
        "optionsEn": ["2 October 1934", "10 October 1934", "16 October 1934", "20 November 1934"]
    },
    # Mocks matching chapters:
    "tgt_pgt_hist_mock_02_q014": {
        "optionsHi": ["1, 4, 2, 3", "2, 1, 3, 4", "3, 2, 4, 1", "4, 3, 1, 2"],
        "optionsEn": ["1, 4, 2, 3", "2, 1, 3, 4", "3, 2, 4, 1", "4, 3, 1, 2"]
    },
    "tgt_pgt_hist_mock_05_q085": {
        "optionsHi": ["बनारस सत्र 1905", "कलकत्ता सत्र 1906", "लाहौर सत्र 1909", "बॉम्बे सत्र 1904"],
        "optionsEn": ["Banaras Session, 1905", "Calcutta Session, 1906", "Lahore Session, 1909", "Bombay Session, 1904"]
    },
    "tgt_pgt_hist_mock_07_q072": {
        "optionsHi": ["केवल 1 और 2", "केवल 2 और 3", "1, 2 और 3", "1, 2, 3 और 4"],
        "optionsEn": ["1 and 2 only", "2 and 3 only", "1, 2 and 3", "All of the above (1, 2, 3 and 4)"]
    },
    "tgt_pgt_hist_mock_10_q102": {
        "optionsHi": ["मार्च 1930", "मई 1930", "जनवरी 1930", "अगस्त 1930"],
        "optionsEn": ["March 1930", "May 1930", "January 1930", "August 1930"]
    }
}

with open('scripts/bad_options_clean_map.json', 'w', encoding='utf-8') as f:
    json.dump(CLEAN_OPTIONS_MAP, f, ensure_ascii=False, indent=2)

print(f"Saved {len(CLEAN_OPTIONS_MAP)} clean option maps to scripts/bad_options_clean_map.json")
