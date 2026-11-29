import json
import glob
import os

files = sorted(glob.glob("tests/teaching/tgt_pgt_geography/topic_tests/*.json"))
print(f"Found {len(files)} files in topic_tests:")
total_qs = 0
for f in files:
    with open(f, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    qs = data.get("questions", [])
    total_qs += len(qs)
    has_en = sum(1 for q in qs if q.get("questionTextEn"))
    has_opts_en = sum(1 for q in qs if q.get("optionsEn") and any(q.get("optionsEn")))
    has_exp_en = sum(1 for q in qs if q.get("explanationEn"))
    print(f"{os.path.basename(f)}: {len(qs)} Qs | QEn: {has_en}/{len(qs)} | OptsEn: {has_opts_en}/{len(qs)} | ExpEn: {has_exp_en}/{len(qs)}")
print(f"Total Qs: {total_qs}")
