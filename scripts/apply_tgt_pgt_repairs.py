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
MANIFEST_PATH = "manifest.json"

def norm_stem(s):
    if not s or not isinstance(s, str):
        return ""
    # Normalize whitespace and lowercase
    return re.sub(r'\s+', ' ', s).strip()

def apply_repairs(repaired_jsonl_path="scripts/tgt_pgt_repaired.jsonl"):
    if not os.path.exists(repaired_jsonl_path):
        print(f"Error: Repaired file {repaired_jsonl_path} does not exist!")
        sys.exit(1)

    print(f"Loading repairs from {repaired_jsonl_path}...")
    repairs_by_id = {}
    repairs_by_hi_stem = {}
    repairs_by_en_stem = {}

    with open(repaired_jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            qid = item.get("questionId")
            q_data = item.get("repaired_question") or item.get("question") or item
            if qid and q_data:
                repairs_by_id[qid] = q_data

                hi_stem = norm_stem(q_data.get("questionTextHi") or q_data.get("question_hi"))
                if len(hi_stem) > 15:
                    repairs_by_hi_stem[hi_stem] = q_data

                en_stem = norm_stem(q_data.get("questionTextEn") or q_data.get("question_en"))
                if len(en_stem) > 15:
                    repairs_by_en_stem[en_stem] = q_data

    print(f"Loaded {len(repairs_by_id)} repaired questions (cross-index: {len(repairs_by_hi_stem)} Hi stems, {len(repairs_by_en_stem)} En stems).")

    # Target all files in full_mocks and topic_tests
    target_files = sorted(glob.glob(os.path.join(ROOT_DIR, "**/*.json"), recursive=True))
    total_replaced = 0
    files_modified = 0

    for fp in target_files:
        with open(fp, 'r', encoding='utf-8') as f:
            data = json.load(f)

        modified = False
        questions = data.get("questions", [])
        for q in questions:
            qid = q.get("questionId") or q.get("id")

            # Match by ID first, then fallback to stem cross-matching (deduplication between mocks and chapters)
            rep = repairs_by_id.get(qid)
            if not rep:
                q_hi_stem = norm_stem(q.get("questionTextHi") or q.get("question_hi"))
                if q_hi_stem in repairs_by_hi_stem:
                    rep = repairs_by_hi_stem[q_hi_stem]
                else:
                    q_en_stem = norm_stem(q.get("questionTextEn") or q.get("question_en"))
                    if q_en_stem in repairs_by_en_stem:
                        rep = repairs_by_en_stem[q_en_stem]

            if rep:
                # Update text fields
                if "questionTextEn" in rep or "question_en" in rep:
                    q["questionTextEn"] = rep.get("questionTextEn") or rep.get("question_en")
                    q["question_en"] = q["questionTextEn"]
                if "questionTextHi" in rep or "question_hi" in rep:
                    q["questionTextHi"] = rep.get("questionTextHi") or rep.get("question_hi")
                    q["question_hi"] = q["questionTextHi"]

                if "optionsEn" in rep or "options_en" in rep:
                    opts_en = rep.get("optionsEn") or rep.get("options_en")
                    q["optionsEn"] = opts_en
                    q["options_en"] = list(opts_en)
                if "optionsHi" in rep or "options_hi" in rep:
                    opts_hi = rep.get("optionsHi") or rep.get("options_hi")
                    q["optionsHi"] = opts_hi
                    q["options_hi"] = list(opts_hi)

                if "explanationEn" in rep or "explanation_en" in rep:
                    q["explanationEn"] = rep.get("explanationEn") or rep.get("explanation_en")
                    q["explanation_en"] = q["explanationEn"]
                if "explanationHi" in rep or "explanation_hi" in rep:
                    q["explanationHi"] = rep.get("explanationHi") or rep.get("explanation_hi")
                    q["explanation_hi"] = q["explanationHi"]

                # Always preserve correct option/indices
                if "correctOption" in rep and rep["correctOption"]:
                    c_opt = rep["correctOption"].upper()
                    c_idx = ord(c_opt) - ord('A')
                    q["correctOption"] = c_opt
                    q["correctOptionsList"] = [c_opt]
                    q["correct_index"] = c_idx
                    q["correct_indices"] = [c_idx]
                else:
                    # Sync existing
                    c_opt = q.get("correctOption")
                    if c_opt:
                        c_idx = ord(c_opt.upper()) - ord('A')
                        q["correct_index"] = c_idx
                        q["correct_indices"] = [c_idx]
                        q["correctOptionsList"] = [c_opt]

                modified = True
                total_replaced += 1

        if modified:
            files_modified += 1
            with open(fp, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Applied repairs to {total_replaced} instances across {files_modified} files.")

if __name__ == "__main__":
    rep_file = sys.argv[1] if len(sys.argv) > 1 else "scripts/tgt_pgt_repaired.jsonl"
    apply_repairs(rep_file)
