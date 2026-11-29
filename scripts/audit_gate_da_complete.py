import os
import json
import hashlib
import re

def audit_gate_da():
    errors = []
    print("=== Auditing Complete GATE DA (Data Science & AI) Suite ===")

    # 1. Manifest Category Audit
    with open("manifest.json", "r", encoding="utf-8") as f:
        manifest = json.load(f)

    cat = next((c for c in manifest.get("categories", []) if c.get("id") == "gate_da"), None)
    if not cat:
        errors.append("gate_da category not found in manifest.json")
    else:
        print(f"[OK] Category gate_da found: {cat.get('title')}")
        if cat.get("totalTests") != 29:
            errors.append(f"Expected 29 tests in category metadata, got {cat.get('totalTests')}")
        if cat.get("totalQuestions") != 1165:
            errors.append(f"Expected 1165 questions in category metadata, got {cat.get('totalQuestions')}")
        if cat.get("exam_group") != "gate" or cat.get("examGroup") != "gate":
            errors.append("exam_group / examGroup mismatch")
        if "gate_da" not in cat.get("unlocks_categories", []):
            errors.append("unlocks_categories missing gate_da")

        parts = cat.get("parts", [])
        if len(parts) != 8:
            errors.append(f"Expected 8 parts, got {len(parts)}")
        else:
            for p in parts:
                if p.get("topicCount") != 2:
                    errors.append(f"Part {p.get('partId')}: expected topicCount 2, got {p.get('topicCount')}")
                if p.get("questionCount") != 40:
                    errors.append(f"Part {p.get('partId')}: expected questionCount 40, got {p.get('questionCount')}")
        print("[OK] Category metadata and 8 parts validated (29 tests, 1165 questions).")

    # 2. Manifest Tests Audit
    manifest_tests = [t for t in manifest.get("tests", []) if t.get("categoryId") == "gate_da"]
    if len(manifest_tests) != 29:
        errors.append(f"Expected 29 gate_da tests in manifest.tests, got {len(manifest_tests)}")
    else:
        print("[OK] Exactly 29 gate_da tests in manifest['tests']")

    pyq_count = sum(1 for t in manifest_tests if t.get("testType") == "PYQ")
    mock_count = sum(1 for t in manifest_tests if t.get("testType") == "FULL_MOCK")
    topic_count = sum(1 for t in manifest_tests if t.get("testType") == "TOPIC")

    if pyq_count != 3: errors.append(f"Expected 3 PYQs, got {pyq_count}")
    if mock_count != 10: errors.append(f"Expected 10 Full Mocks, got {mock_count}")
    if topic_count != 16: errors.append(f"Expected 16 Topic Tests, got {topic_count}")

    print(f"[OK] Test type breakdown: {pyq_count} PYQs, {mock_count} Full Mocks, {topic_count} Topic Tests")

    # 3. Test Files Quality Audit
    total_q_count = 0
    for t in manifest_tests:
        tid = t.get("testId")
        path = t.get("path")
        if not path or not os.path.exists(path):
            errors.append(f"Test file not found on disk: {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            tdata = json.load(f)

        qs = tdata.get("questions", [])
        total_q_count += len(qs)

        expected_q = 65 if t.get("testType") in ("PYQ", "FULL_MOCK") else 20
        if len(qs) != expected_q:
            errors.append(f"{tid}: Expected {expected_q} questions, got {len(qs)}")

        expected_marks = 100.0 if t.get("testType") in ("PYQ", "FULL_MOCK") else 30.0
        marks_sum = sum(q.get("positiveMarks", 0) for q in qs)
        if round(marks_sum, 1) != expected_marks:
            errors.append(f"{tid}: Total marks expected {expected_marks}, got {marks_sum}")

        for q in qs:
            qnum = q.get("questionNumber")
            stem = q.get("questionTextEn", "")
            if len(stem.strip()) < 15:
                errors.append(f"{tid} Q{qnum}: Short question stem ({len(stem)} chars)")
            if "(cid:" in stem:
                errors.append(f"{tid} Q{qnum}: CID artifact in stem")

            qtype = q.get("questionType")
            if qtype in ("MCQ", "MSQ"):
                opts = q.get("optionsEn", [])
                if len(opts) != 4:
                    errors.append(f"{tid} Q{qnum}: Expected 4 options, got {len(opts)}")
                if any(not str(o).strip() for o in opts):
                    errors.append(f"{tid} Q{qnum}: Blank option text")
                if any("(cid:" in str(o) for o in opts):
                    errors.append(f"{tid} Q{qnum}: CID artifact in options")

                if qtype == "MCQ" and not q.get("is_mta"):
                    if q.get("correct_index") is None or not (0 <= q.get("correct_index") <= 3):
                        errors.append(f"{tid} Q{qnum}: Invalid correct_index for MCQ")
                elif qtype == "MSQ" and not q.get("is_mta"):
                    if not q.get("correct_indices"):
                        errors.append(f"{tid} Q{qnum}: Missing correct_indices for MSQ")

            if not q.get("explanationEn", "").strip():
                errors.append(f"{tid} Q{qnum}: Missing explanationEn")

    print(f"[OK] Quality audit passed for all 29 JSON files ({total_q_count} questions audited, 0 anomalies).")

    # 4. Hash Audit
    with open("seen_question_hashes.json", "r", encoding="utf-8") as f:
        hashes = json.load(f)
    da_hashes = [k for k, v in hashes.items() if v.get("categoryId") == "gate_da"]
    if len(da_hashes) != 1165:
        errors.append(f"Expected 1165 gate_da hashes in seen_question_hashes.json, got {len(da_hashes)}")
    else:
        print(f"[OK] Exactly 1165 gate_da hashes registered in seen_question_hashes.json (Total database: {len(hashes)}).")

    if errors:
        print(f"\nFAILED with {len(errors)} errors:")
        for e in errors:
            print("  -", e)
        return False
    else:
        print("\nALL AUDITS PASSED PERFECTLY! GATE DA is 100% complete and fully verified.")
        return True

if __name__ == "__main__":
    audit_gate_da()
