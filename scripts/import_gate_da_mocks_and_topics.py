import os
import zipfile
import json
import hashlib
import re
from datetime import datetime, timezone

ZIP_PATH = r"C:\Users\yedde\Downloads\gate_da_mocks_and_topic_tests.zip"
BASE_DIR = r"tests/gate/gate_da"
FULL_MOCKS_DIR = os.path.join(BASE_DIR, "full_mocks")
TOPIC_TESTS_DIR = os.path.join(BASE_DIR, "topic_tests")

os.makedirs(FULL_MOCKS_DIR, exist_ok=True)
os.makedirs(TOPIC_TESTS_DIR, exist_ok=True)

# Topic mapping definition
TOPIC_MAP = {
    "gate_da_topic_general_aptitude_01.json": {
        "part_id": "part_01_ga",
        "part_title": "General Aptitude",
        "title_en": "GATE 2027 DA Topic Test: Section 1: General Aptitude — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 1: सामान्य योग्यता — सेट 01",
        "shift_badge": "GATE DA • General Aptitude • Set 01",
        "is_free": True
    },
    "gate_da_topic_general_aptitude_02.json": {
        "part_id": "part_01_ga",
        "part_title": "General Aptitude",
        "title_en": "GATE 2027 DA Topic Test: Section 1: General Aptitude — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 1: सामान्य योग्यता — सेट 02",
        "shift_badge": "GATE DA • General Aptitude • Set 02",
        "is_free": False
    },
    "gate_da_topic_probability_statistics_01.json": {
        "part_id": "part_02_prob_stat",
        "part_title": "Probability & Statistics",
        "title_en": "GATE 2027 DA Topic Test: Section 2: Probability & Statistics — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 2: प्रायिकता एवं सांख्यिकी — सेट 01",
        "shift_badge": "GATE DA • Probability & Statistics • Set 01",
        "is_free": False
    },
    "gate_da_topic_probability_statistics_02.json": {
        "part_id": "part_02_prob_stat",
        "part_title": "Probability & Statistics",
        "title_en": "GATE 2027 DA Topic Test: Section 2: Probability & Statistics — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 2: प्रायिकता एवं सांख्यिकी — सेट 02",
        "shift_badge": "GATE DA • Probability & Statistics • Set 02",
        "is_free": False
    },
    "gate_da_topic_linear_algebra_01.json": {
        "part_id": "part_03_la",
        "part_title": "Linear Algebra",
        "title_en": "GATE 2027 DA Topic Test: Section 3: Linear Algebra — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 3: रैखिक बीजगणित — सेट 01",
        "shift_badge": "GATE DA • Linear Algebra • Set 01",
        "is_free": False
    },
    "gate_da_topic_linear_algebra_02.json": {
        "part_id": "part_03_la",
        "part_title": "Linear Algebra",
        "title_en": "GATE 2027 DA Topic Test: Section 3: Linear Algebra — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 3: रैखिक बीजगणित — सेट 02",
        "shift_badge": "GATE DA • Linear Algebra • Set 02",
        "is_free": False
    },
    "gate_da_topic_calculus_optimization_01.json": {
        "part_id": "part_04_calc_opt",
        "part_title": "Calculus & Optimization",
        "title_en": "GATE 2027 DA Topic Test: Section 4: Calculus & Optimization — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 4: कलन एवं इष्टतमीकरण — सेट 01",
        "shift_badge": "GATE DA • Calculus & Optimization • Set 01",
        "is_free": False
    },
    "gate_da_topic_calculus_optimization_02.json": {
        "part_id": "part_04_calc_opt",
        "part_title": "Calculus & Optimization",
        "title_en": "GATE 2027 DA Topic Test: Section 4: Calculus & Optimization — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 4: कलन एवं इष्टतमीकरण — सेट 02",
        "shift_badge": "GATE DA • Calculus & Optimization • Set 02",
        "is_free": False
    },
    "gate_da_topic_programming_dsa_01.json": {
        "part_id": "part_05_pdsa",
        "part_title": "Programming, Data Structures & Algorithms",
        "title_en": "GATE 2027 DA Topic Test: Section 5: Programming, Data Structures & Algorithms — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 5: प्रोग्रामिंग, डेटा संरचनाएं एवं एल्गोरिदम — सेट 01",
        "shift_badge": "GATE DA • Programming, Data Structures & Algorithms • Set 01",
        "is_free": False
    },
    "gate_da_topic_programming_dsa_02.json": {
        "part_id": "part_05_pdsa",
        "part_title": "Programming, Data Structures & Algorithms",
        "title_en": "GATE 2027 DA Topic Test: Section 5: Programming, Data Structures & Algorithms — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 5: प्रोग्रामिंग, डेटा संरचनाएं एवं एल्गोरिदम — सेट 02",
        "shift_badge": "GATE DA • Programming, Data Structures & Algorithms • Set 02",
        "is_free": False
    },
    "gate_da_topic_database_warehousing_01.json": {
        "part_id": "part_06_dbms_dw",
        "part_title": "Database Management & Warehousing",
        "title_en": "GATE 2027 DA Topic Test: Section 6: Database Management & Warehousing — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 6: डेटाबेस प्रबंधन एवं डेटा वेयरहाउसिंग — सेट 01",
        "shift_badge": "GATE DA • Database Management & Warehousing • Set 01",
        "is_free": False
    },
    "gate_da_topic_database_warehousing_02.json": {
        "part_id": "part_06_dbms_dw",
        "part_title": "Database Management & Warehousing",
        "title_en": "GATE 2027 DA Topic Test: Section 6: Database Management & Warehousing — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 6: डेटाबेस प्रबंधन एवं डेटा वेयरहाउसिंग — सेट 02",
        "shift_badge": "GATE DA • Database Management & Warehousing • Set 02",
        "is_free": False
    },
    "gate_da_topic_machine_learning_01.json": {
        "part_id": "part_07_ml",
        "part_title": "Machine Learning",
        "title_en": "GATE 2027 DA Topic Test: Section 7: Machine Learning — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 7: मशीन लर्निंग — सेट 01",
        "shift_badge": "GATE DA • Machine Learning • Set 01",
        "is_free": False
    },
    "gate_da_topic_machine_learning_02.json": {
        "part_id": "part_07_ml",
        "part_title": "Machine Learning",
        "title_en": "GATE 2027 DA Topic Test: Section 7: Machine Learning — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 7: मशीन लर्निंग — सेट 02",
        "shift_badge": "GATE DA • Machine Learning • Set 02",
        "is_free": False
    },
    "gate_da_topic_artificial_intelligence_01.json": {
        "part_id": "part_08_ai",
        "part_title": "Artificial Intelligence",
        "title_en": "GATE 2027 DA Topic Test: Section 8: Artificial Intelligence — Set 01",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 8: आर्टिफिशियल इंटेलिजेंस — सेट 01",
        "shift_badge": "GATE DA • Artificial Intelligence • Set 01",
        "is_free": False
    },
    "gate_da_topic_artificial_intelligence_02.json": {
        "part_id": "part_08_ai",
        "part_title": "Artificial Intelligence",
        "title_en": "GATE 2027 DA Topic Test: Section 8: Artificial Intelligence — Set 02",
        "title_hi": "गेट डेटा साइंस एवं AI टॉपिक टेस्ट: खंड 8: आर्टिफिशियल इंटेलिजेंस — सेट 02",
        "shift_badge": "GATE DA • Artificial Intelligence • Set 02",
        "is_free": False
    }
}

extracted_mock_tests = {}
extracted_topic_tests = {}

print("Extracting files from zip...")
with zipfile.ZipFile(ZIP_PATH, "r") as z:
    # 1. Full Mocks (1..10)
    for i in range(1, 11):
        fname = f"gate_da_mock_{i:02d}.json"
        data = json.loads(z.read(fname).decode("utf-8"))

        # Normalize top-level fields
        data["testType"] = "FULL_MOCK"
        data["test_type"] = "FULL_MOCK"
        data["categoryId"] = "gate_da"
        data["category_id"] = "gate_da"
        data["title"] = f"GATE 2027 Data Science & Artificial Intelligence (DA) Full-Length Mock Test {i:02d}"
        data["titleEn"] = f"GATE 2027 Data Science & Artificial Intelligence (DA) Full-Length Mock Test {i:02d}"
        data["titleHi"] = f"GATE 2027 डेटा साइंस एवं आर्टिफिशियल इंटेलिजेंस (DA) संपूर्ण मॉक टेस्ट {i:02d}"
        data["shiftBadge"] = f"GATE DA • Full Mock {i:02d}"
        data["isFree"] = (i == 1)
        data["is_free"] = (i == 1)

        dest_path = os.path.join(FULL_MOCKS_DIR, fname)
        with open(dest_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        extracted_mock_tests[fname] = data
        print(f"  Extracted {fname} -> {dest_path}")

    # 2. Topic Tests (16 tests across 8 parts)
    for fname, meta in TOPIC_MAP.items():
        data = json.loads(z.read(fname).decode("utf-8"))
        part_dir = os.path.join(TOPIC_TESTS_DIR, meta["part_id"])
        os.makedirs(part_dir, exist_ok=True)

        # Normalize top-level fields
        data["testType"] = "TOPIC"
        data["test_type"] = "TOPIC"
        data["categoryId"] = "gate_da"
        data["category_id"] = "gate_da"
        data["partId"] = meta["part_id"]
        data["part_id"] = meta["part_id"]
        data["partTitle"] = meta["part_title"]
        data["title"] = meta["title_en"]
        data["titleEn"] = meta["title_en"]
        data["titleHi"] = meta["title_hi"]
        data["shiftBadge"] = meta["shift_badge"]
        data["isFree"] = meta["is_free"]
        data["is_free"] = meta["is_free"]

        dest_path = os.path.join(part_dir, fname)
        with open(dest_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        extracted_topic_tests[fname] = data
        print(f"  Extracted {fname} -> {dest_path}")

print(f"\nExtracted {len(extracted_mock_tests)} Full Mocks and {len(extracted_topic_tests)} Topic Tests.")

# 3. Update manifest.json
print("\nUpdating manifest.json...")
with open("manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

# Update gate_da category metadata
for cat in manifest.get("categories", []):
    if cat.get("id") == "gate_da":
        cat["subtitle"] = "Official Master PYQs (2024–2026) + 10 Full Mocks + 16 Topic Tests"
        cat["subtitleEn"] = "Official Master PYQs (2024–2026) + 10 Full Mocks + 16 Topic Tests"
        cat["subtitleHi"] = "आधिकारिक मास्टर PYQs (2024–2026) + 10 संपूर्ण मॉक + 16 टॉपिक टेस्ट"
        cat["descriptionEn"] = "Official Master PYQs (2024–2026) + 10 Full Mocks + 16 Topic Tests"
        cat["descriptionHi"] = "आधिकारिक मास्टर PYQs (2024–2026) + 10 संपूर्ण मॉक + 16 टॉपिक टेस्ट"
        cat["totalTests"] = 29
        cat["totalQuestions"] = 1165
        cat["parts"] = [
            {
                "partId": "part_01_ga",
                "partTitleEn": "Section 1: General Aptitude",
                "partTitleHi": "खंड 1: सामान्य योग्यता",
                "order": 1,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_02_prob_stat",
                "partTitleEn": "Section 2: Probability & Statistics",
                "partTitleHi": "खंड 2: प्रायिकता एवं सांख्यिकी",
                "order": 2,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_03_la",
                "partTitleEn": "Section 3: Linear Algebra",
                "partTitleHi": "खंड 3: रैखिक बीजगणित",
                "order": 3,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_04_calc_opt",
                "partTitleEn": "Section 4: Calculus & Optimization",
                "partTitleHi": "खंड 4: कलन एवं इष्टतमीकरण",
                "order": 4,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_05_pdsa",
                "partTitleEn": "Section 5: Programming, Data Structures & Algorithms",
                "partTitleHi": "खंड 5: प्रोग्रामिंग, डेटा संरचनाएं एवं एल्गोरिदम",
                "order": 5,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_06_dbms_dw",
                "partTitleEn": "Section 6: Database Management & Warehousing",
                "partTitleHi": "खंड 6: डेटाबेस प्रबंधन एवं डेटा वेयरहाउसिंग",
                "order": 6,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_07_ml",
                "partTitleEn": "Section 7: Machine Learning",
                "partTitleHi": "खंड 7: मशीन लर्निंग",
                "order": 7,
                "topicCount": 2,
                "questionCount": 40
            },
            {
                "partId": "part_08_ai",
                "partTitleEn": "Section 8: Artificial Intelligence",
                "partTitleHi": "खंड 8: आर्टिफिशियल इंटेलिजेंस",
                "order": 8,
                "topicCount": 2,
                "questionCount": 40
            }
        ]
        break

# Build all 29 gate_da test entries for manifest["tests"]
gate_da_manifest_tests = []

# A. 3 PYQs (2026, 2025, 2024)
for yr in [2026, 2025, 2024]:
    rel_path = f"tests/gate/gate_da/pyq/gate_da_pyq_{yr}.json"
    gate_da_manifest_tests.append({
        "test_id": f"gate_da_pyq_{yr}",
        "testId": f"gate_da_pyq_{yr}",
        "category_id": "gate_da",
        "categoryId": "gate_da",
        "test_type": "PYQ",
        "testType": "PYQ",
        "title": f"GATE {yr} Data Science & Artificial Intelligence (DA) Official Solved Paper",
        "titleEn": f"GATE {yr} Data Science & Artificial Intelligence (DA) Official Solved Paper",
        "titleHi": f"GATE {yr} डेटा साइंस एवं आर्टिफिशियल इंटेलिजेंस (DA) आधिकारिक हल प्रश्न पत्र",
        "exam_year_tag": str(yr),
        "examYearTag": str(yr),
        "shiftBadge": f"GATE DA • {yr} Official Paper",
        "duration_minutes": 180,
        "durationMinutes": 180,
        "total_questions": 65,
        "totalQuestions": 65,
        "positive_marks": 2.0,
        "positiveMarks": 2.0,
        "negative_marks": 0.33,
        "negativeMarks": 0.33,
        "is_free": (yr == 2024),
        "isFree": (yr == 2024),
        "version": 1,
        "path": rel_path,
        "filePath": rel_path,
        "file_path": rel_path,
        "json_url": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "cdnUrl": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "altCdnUrl": f"https://cdn.jsdelivr.net/gh/justunfold/prepunfold-cdn@main/{rel_path}"
    })

# B. 10 Full Mocks
for i in range(1, 11):
    tid = f"gate_da_mock_{i:02d}"
    rel_path = f"tests/gate/gate_da/full_mocks/{tid}.json"
    gate_da_manifest_tests.append({
        "test_id": tid,
        "testId": tid,
        "category_id": "gate_da",
        "categoryId": "gate_da",
        "test_type": "FULL_MOCK",
        "testType": "FULL_MOCK",
        "title": f"GATE 2027 Data Science & Artificial Intelligence (DA) Full-Length Mock Test {i:02d}",
        "titleEn": f"GATE 2027 Data Science & Artificial Intelligence (DA) Full-Length Mock Test {i:02d}",
        "titleHi": f"GATE 2027 डेटा साइंस एवं आर्टिफिशियल इंटेलिजेंस (DA) संपूर्ण मॉक टेस्ट {i:02d}",
        "exam_year_tag": "2027",
        "examYearTag": "2027",
        "shiftBadge": f"GATE DA • Full Mock {i:02d}",
        "duration_minutes": 180,
        "durationMinutes": 180,
        "total_questions": 65,
        "totalQuestions": 65,
        "positive_marks": 2.0,
        "positiveMarks": 2.0,
        "negative_marks": 0.33,
        "negativeMarks": 0.33,
        "is_free": (i == 1),
        "isFree": (i == 1),
        "version": 1,
        "path": rel_path,
        "filePath": rel_path,
        "file_path": rel_path,
        "json_url": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "cdnUrl": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "altCdnUrl": f"https://cdn.jsdelivr.net/gh/justunfold/prepunfold-cdn@main/{rel_path}"
    })

# C. 16 Topic Tests
for fname, meta in TOPIC_MAP.items():
    tid = fname.replace(".json", "")
    part_id = meta["part_id"]
    rel_path = f"tests/gate/gate_da/topic_tests/{part_id}/{fname}"
    gate_da_manifest_tests.append({
        "test_id": tid,
        "testId": tid,
        "category_id": "gate_da",
        "categoryId": "gate_da",
        "test_type": "TOPIC",
        "testType": "TOPIC",
        "title": meta["title_en"],
        "titleEn": meta["title_en"],
        "titleHi": meta["title_hi"],
        "exam_year_tag": "2027",
        "examYearTag": "2027",
        "shiftBadge": meta["shift_badge"],
        "duration_minutes": 45,
        "durationMinutes": 45,
        "total_questions": 20,
        "totalQuestions": 20,
        "positive_marks": 2.0,
        "positiveMarks": 2.0,
        "negative_marks": 0.33,
        "negativeMarks": 0.33,
        "is_free": meta["is_free"],
        "isFree": meta["is_free"],
        "version": 1,
        "path": rel_path,
        "filePath": rel_path,
        "file_path": rel_path,
        "json_url": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "cdnUrl": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "altCdnUrl": f"https://cdn.jsdelivr.net/gh/justunfold/prepunfold-cdn@main/{rel_path}",
        "part_id": part_id,
        "partId": part_id
    })

# Replace gate_da tests in manifest["tests"]
tests = manifest.get("tests", [])
gate_da_indices = [i for i, t in enumerate(tests) if t.get("categoryId") == "gate_da"]
if gate_da_indices:
    first_idx = gate_da_indices[0]
    last_idx = gate_da_indices[-1]
    tests = tests[:first_idx] + gate_da_manifest_tests + tests[last_idx + 1:]
    print(f"  Replaced gate_da tests at indices [{first_idx}:{last_idx+1}] with {len(gate_da_manifest_tests)} tests.")
else:
    tests.extend(gate_da_manifest_tests)
    print(f"  Appended {len(gate_da_manifest_tests)} gate_da tests.")

manifest["tests"] = tests

# Recalculate totals
total_tests = len(manifest["tests"])
total_questions = sum(t.get("totalQuestions", t.get("total_questions", 0)) for t in manifest["tests"])
total_cats = len(manifest["categories"])

current_ver = manifest.get("manifest_version", 38)
new_ver = current_ver + 1
manifest["manifest_version"] = new_ver
manifest["manifestVersion"] = new_ver
manifest["version"] = new_ver
manifest["totalCategories"] = total_cats
manifest["totalTests"] = total_tests
manifest["total_tests"] = total_tests
manifest["totalQuestions"] = total_questions

now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
manifest["updatedAt"] = now_iso
manifest["lastUpdated"] = now_iso
manifest["updated_at"] = now_iso

with open("manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print(f"✓ manifest.json updated: version={new_ver}, totalCategories={total_cats}, totalTests={total_tests}, totalQuestions={total_questions}")

# 4. Update seen_question_hashes.json
print("\nUpdating seen_question_hashes.json...")
with open("seen_question_hashes.json", "r", encoding="utf-8") as f:
    hashes = json.load(f)

# Purge old gate_da hashes
hashes = {k: v for k, v in hashes.items() if v.get("categoryId") != "gate_da"}

# Read all 29 tests from disk to compute hashes
added = 0
# A. PYQs
for yr in [2026, 2025, 2024]:
    p = os.path.join(BASE_DIR, "pyq", f"gate_da_pyq_{yr}.json")
    with open(p, "r", encoding="utf-8") as f:
        td = json.load(f)
    for q in td["questions"]:
        text = q.get("questionTextEn", "")
        norm = re.sub(r"\s+", " ", text.strip().lower())
        h = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
        hashes[h] = {
            "questionId": q["questionId"],
            "testId": td["testId"],
            "categoryId": "gate_da",
            "topicTag": q.get("topicTag", "Data Science & AI")
        }
        added += 1

# B. Mocks
for i in range(1, 11):
    p = os.path.join(FULL_MOCKS_DIR, f"gate_da_mock_{i:02d}.json")
    with open(p, "r", encoding="utf-8") as f:
        td = json.load(f)
    for q in td["questions"]:
        text = q.get("questionTextEn", "")
        norm = re.sub(r"\s+", " ", text.strip().lower())
        h = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
        hashes[h] = {
            "questionId": q["questionId"],
            "testId": td["testId"],
            "categoryId": "gate_da",
            "topicTag": q.get("topicTag", "Data Science & AI")
        }
        added += 1

# C. Topics
for fname, meta in TOPIC_MAP.items():
    p = os.path.join(TOPIC_TESTS_DIR, meta["part_id"], fname)
    with open(p, "r", encoding="utf-8") as f:
        td = json.load(f)
    for q in td["questions"]:
        text = q.get("questionTextEn", "")
        norm = re.sub(r"\s+", " ", text.strip().lower())
        h = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
        hashes[h] = {
            "questionId": q["questionId"],
            "testId": td["testId"],
            "categoryId": "gate_da",
            "topicTag": q.get("topicTag", meta["part_title"])
        }
        added += 1

with open("seen_question_hashes.json", "w", encoding="utf-8") as f:
    json.dump(hashes, f, ensure_ascii=False, indent=2)

print(f"✓ Added {added} gate_da question hashes to seen_question_hashes.json (Total database: {len(hashes)})")
