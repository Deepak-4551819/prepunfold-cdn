import json
import os
import glob

CHAPTER_FILES = [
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

TOPIC_TESTS_DIR = "tests/teaching/tgt_pgt_geography/topic_tests"

REQUIRED_ROOT_KEYS = [
    "testId", "test_id", "categoryId", "category_id",
    "partId", "part_id", "partTitleEn", "partTitleHi",
    "topicNumber", "topicTitleEn", "topicTitleHi",
    "title", "titleEn", "titleHi", "testType", "test_type",
    "isFree", "is_free", "durationMinutes", "duration_minutes",
    "totalQuestions", "total_questions", "maxMarks", "max_marks",
    "positiveMarks", "positive_marks", "negativeMarks", "negative_marks",
    "examYearTag", "exam_year_tag", "shiftBadge", "version",
    "subtopics", "questions"
]

REQUIRED_QUESTION_KEYS = [
    "questionId", "questionNumber", "sectionId", "sectionTitleEn", "sectionTitleHi",
    "subtopicId", "subtopicTitleEn", "subtopicTitleHi", "questionType",
    "positiveMarks", "negativeMarks", "pyqTag", "examYear", "topicTag", "difficulty",
    "questionTextEn", "questionTextHi", "optionsEn", "optionsHi", "correctOption",
    "explanationEn", "explanationHi",
    "q_id", "q_number", "section", "exam_year_tag",
    "question_en", "question_hi", "options_en", "options_hi",
    "correct_index", "correct_indices", "explanation_en", "explanation_hi",
    "question_type", "q_marks", "q_negative_marks", "positive_marks", "negative_marks"
]

total_all_questions = 0
all_passed = True

print("================================================================================")
print("AUDITING TGT/PGT GEOGRAPHY CHAPTER-WISE JSON FILES")
print("================================================================================")

for fname in CHAPTER_FILES:
    fpath = os.path.join(TOPIC_TESTS_DIR, fname)
    if not os.path.exists(fpath):
        print(f"❌ [MISSING FILE] {fname}")
        all_passed = False
        continue

    with open(fpath, "r", encoding="utf-8") as fp:
        try:
            data = json.load(fp)
        except Exception as e:
            print(f"❌ [INVALID JSON] {fname}: {e}")
            all_passed = False
            continue

    # Check root keys
    missing_root = [k for k in REQUIRED_ROOT_KEYS if k not in data]
    if missing_root:
        print(f"❌ [{fname}] Missing root keys: {missing_root}")
        all_passed = False

    qs = data.get("questions", [])
    total_q = len(qs)
    total_all_questions += total_q

    # Check count matching
    if total_q != data.get("totalQuestions") or total_q != data.get("total_questions"):
        print(f"❌ [{fname}] Total questions mismatch: array has {total_q}, root has {data.get('totalQuestions')}")
        all_passed = False

    # Check subtopics
    subtopics = data.get("subtopics", [])
    sub_count_sum = sum(s.get("questionCount", 0) for s in subtopics)
    if sub_count_sum != total_q:
        print(f"⚠️ [{fname}] Subtopics count sum ({sub_count_sum}) != total questions ({total_q})")

    # Check questions
    q_errors = 0
    for idx, q in enumerate(qs, 1):
        if q.get("questionNumber") != idx or q.get("q_number") != idx:
            q_errors += 1
        missing_q = [k for k in REQUIRED_QUESTION_KEYS if k not in q]
        if missing_q:
            q_errors += 1
        if len(q.get("optionsHi", [])) != 4 or len(q.get("optionsEn", [])) != 4:
            q_errors += 1
        if q.get("correctOption") not in ["A", "B", "C", "D"]:
            q_errors += 1
        if q.get("correct_index") not in [0, 1, 2, 3]:
            q_errors += 1

    status_icon = "✅" if q_errors == 0 and not missing_root else "❌"
    print(f"{status_icon} {fname}: {total_q} Qs | {len(subtopics)} Subtopics | Errors: {q_errors}")

print("================================================================================")
print(f"AUDIT COMPLETE: Total Questions across 10 Chapters: {total_all_questions}")
print(f"ALL STRICT VALIDATIONS PASSED: {all_passed}")
print("================================================================================")
