import json
import os
import glob

OLD_FILES = [
    "tgt_pgt_geo_ch01_geographical_thought.json",
    "tgt_pgt_geo_ch02_physical_geography_solar_system.json",
    "tgt_pgt_geo_ch03_geomorphology_part1.json",
    "tgt_pgt_geo_ch04_geomorphology_part2.json",
    "tgt_pgt_geo_ch05_climatology_part1.json",
    "tgt_pgt_geo_ch06_climatology_part2.json",
    "tgt_pgt_geo_ch07_oceanography_hydrosphere.json",
    "tgt_pgt_geo_ch08_biogeography_ecosystem.json",
    "tgt_pgt_geo_ch09_human_geography_part1.json",
    "tgt_pgt_geo_ch10_human_geography_part2.json",
    "tgt_pgt_geo_ch11_economic_geography_part1.json",
    "tgt_pgt_geo_ch12_economic_geography_part2.json",
    "tgt_pgt_geo_ch13_geography_india_physical.json",
    "tgt_pgt_geo_ch14_geography_india_economic.json",
    "tgt_pgt_geo_ch15_cartography_miscellaneous.json"
]

TOPIC_TESTS_DIR = "tests/teaching/tgt_pgt_geography/topic_tests"

# 1. Remove obsolete old files
for old_f in OLD_FILES:
    old_p = os.path.join(TOPIC_TESTS_DIR, old_f)
    if os.path.exists(old_p):
        os.remove(old_p)
        print(f"Removed old obsolete file: {old_f}")

# 2. Update manifest.json
MANIFEST_PATH = "manifest.json"
with open(MANIFEST_PATH, "r", encoding="utf-8") as fp:
    manifest = json.load(fp)

# Find where old topic tests were in manifest["tests"]
tests = manifest.get("tests", [])
new_tests = []
old_topic_test_ids = {os.path.splitext(f)[0] for f in OLD_FILES}

# Load the 10 authentic new chapter files
NEW_CHAPTER_FILES = [
    "tgt_pgt_geo_ch01_meaning_scope.json",
    "tgt_pgt_geo_ch02_physical_geography.json",
    "tgt_pgt_geo_ch03_lithosphere.json",
    "tgt_pgt_geo_ch04_atmosphere.json",
    "tgt_pgt_geo_ch05_hydrosphere.json",
    "tgt_pgt_geo_ch06_biosphere.json",
    "tgt_pgt_geo_ch07_human_settlement_geography.json",
    "tgt_pgt_geo_ch08_economic_geography.json",
    "tgt_pgt_geo_ch09_indian_geography.json",
    "tgt_pgt_geo_ch10_miscellaneous.json"
]

manifest_entries = []
for fname in NEW_CHAPTER_FILES:
    fpath = os.path.join(TOPIC_TESTS_DIR, fname)
    with open(fpath, "r", encoding="utf-8") as fp:
        d = json.load(fp)
    rel_path = f"tests/teaching/tgt_pgt_geography/topic_tests/{fname}".replace("\\", "/")
    entry = {
        "test_id": d["testId"],
        "testId": d["testId"],
        "category_id": d["categoryId"],
        "categoryId": d["categoryId"],
        "part_id": d["partId"],
        "partId": d["partId"],
        "partTitleEn": d["partTitleEn"],
        "partTitleHi": d["partTitleHi"],
        "test_type": "TOPIC",
        "testType": "TOPIC",
        "title": d["title"],
        "titleEn": d["titleEn"],
        "titleHi": d["titleHi"],
        "exam_year_tag": d["examYearTag"],
        "examYearTag": d["examYearTag"],
        "shiftBadge": d["shiftBadge"],
        "duration_minutes": d["durationMinutes"],
        "durationMinutes": d["durationMinutes"],
        "total_questions": d["totalQuestions"],
        "totalQuestions": d["totalQuestions"],
        "max_marks": d["maxMarks"],
        "maxMarks": d["maxMarks"],
        "positive_marks": d["positiveMarks"],
        "positiveMarks": d["positiveMarks"],
        "negative_marks": d["negativeMarks"],
        "negativeMarks": d["negativeMarks"],
        "is_free": d["isFree"],
        "isFree": d["isFree"],
        "version": d["version"],
        "path": rel_path,
        "filePath": rel_path,
        "file_path": rel_path,
        "json_url": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "cdnUrl": f"https://cdn.jsdelivr.net/gh/Deepak-4551819/prepunfold-cdn@main/{rel_path}",
        "altCdnUrl": f"https://cdn.jsdelivr.net/gh/justunfold/prepunfold-cdn@main/{rel_path}"
    }
    manifest_entries.append(entry)

# Replace old topic tests with new ones in manifest["tests"]
inserted = False
for t in tests:
    tid = t.get("test_id") or t.get("testId")
    if tid in old_topic_test_ids:
        if not inserted:
            new_tests.extend(manifest_entries)
            inserted = True
    else:
        new_tests.append(t)

if not inserted:
    new_tests.extend(manifest_entries)

manifest["tests"] = new_tests

# Also update the category totals in manifest["categories"]
total_geo_qs = sum(t.get("total_questions", t.get("totalQuestions", 0)) for t in new_tests if (t.get("category_id") == "tgt_pgt_geography" or t.get("categoryId") == "tgt_pgt_geography"))
total_geo_tests = sum(1 for t in new_tests if (t.get("category_id") == "tgt_pgt_geography" or t.get("categoryId") == "tgt_pgt_geography"))

for cat in manifest.get("categories", []):
    if cat.get("id") == "tgt_pgt_geography" or cat.get("categoryId") == "tgt_pgt_geography":
        cat["totalTests"] = total_geo_tests
        cat["totalQuestions"] = total_geo_qs
        print(f"Updated category 'tgt_pgt_geography': {total_geo_tests} tests, {total_geo_qs} questions.")

with open(MANIFEST_PATH, "w", encoding="utf-8") as fp:
    json.dump(manifest, fp, ensure_ascii=False, indent=2)

print(f"Successfully updated {MANIFEST_PATH} with {len(manifest_entries)} new chapter tests.")
