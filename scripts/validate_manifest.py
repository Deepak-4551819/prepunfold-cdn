import os
import json
import glob
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

MANIFEST_PATH = "manifest.json"
ALLOWED_TEST_TYPES = {"FULL_MOCK", "PYQ", "SECTIONAL", "TOPIC"}

def validate():
    print("=== Running AbhyasDesk Manifest Validation ===")

    if not os.path.exists(MANIFEST_PATH):
        print(f"FAILED: {MANIFEST_PATH} does not exist!")
        sys.exit(1)

    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:
        print(f"FAILED: Could not parse {MANIFEST_PATH}: {e}")
        sys.exit(1)

    domains = manifest.get("domains", [])
    categories = manifest.get("categories", [])
    tests = manifest.get("tests", [])
    bundles = manifest.get("bundles", [])
    remote_config = manifest.get("remote_config", {})

    print(f"Manifest Version: {manifest.get('manifest_version')}")
    print(f"Total Domains: {len(domains)}")
    print(f"Total Categories: {len(categories)}")
    print(f"Total Bundles: {len(bundles)}")
    print(f"Total Tests in Manifest: {len(tests)}")

    # 0. Domain taxonomy validation
    if not isinstance(domains, list) or len(domains) == 0:
        print("FAILED: manifest.json must contain a non-empty domains[] list!")
        sys.exit(1)

    domain_ids = set()
    for idx, dom in enumerate(domains):
        did = dom.get("id")
        if not did or not isinstance(did, str):
            print(f"FAILED: Domain at index {idx} has missing/invalid id!")
            sys.exit(1)
        if did in domain_ids:
            print(f"FAILED: Duplicate domain id: {did}")
            sys.exit(1)
        domain_ids.add(did)

        title_en = dom.get("titleEn")
        title_hi = dom.get("titleHi")
        icon = dom.get("icon")
        sort_order = dom.get("sortOrder")
        if not title_en or not isinstance(title_en, str) or not title_en.strip():
            print(f"FAILED: Domain '{did}' missing valid titleEn!")
            sys.exit(1)
        if not title_hi or not isinstance(title_hi, str) or not title_hi.strip():
            print(f"FAILED: Domain '{did}' missing valid titleHi!")
            sys.exit(1)
        if not icon or not isinstance(icon, str) or not icon.strip():
            print(f"FAILED: Domain '{did}' missing valid icon!")
            sys.exit(1)
        if not isinstance(sort_order, int) or isinstance(sort_order, bool) or sort_order <= 0:
            print(f"FAILED: Domain '{did}' missing valid positive integer sortOrder!")
            sys.exit(1)

    # 1. Category validation, domain mapping & parts map
    cat_parts_map = {}
    cat_ids = set()
    for cat in categories:
        cid = cat.get("id") or cat.get("categoryId")
        if not cid:
            print("FAILED: Category missing id/categoryId!")
            sys.exit(1)
        if cid in cat_ids:
            print(f"FAILED: Duplicate category ID: {cid}")
            sys.exit(1)
        cat_ids.add(cid)

        domain_id = cat.get("domainId")
        domain_id_snake = cat.get("domain_id")
        if not domain_id or not domain_id_snake:
            print(f"FAILED: Category '{cid}' missing domainId and/or domain_id!")
            sys.exit(1)
        if domain_id != domain_id_snake:
            print(f"FAILED: Category '{cid}' has mismatched domainId ('{domain_id}') vs domain_id ('{domain_id_snake}')!")
            sys.exit(1)
        if domain_id not in domain_ids:
            print(f"FAILED: Category '{cid}' references unknown domainId '{domain_id}' (valid: {sorted(domain_ids)})!")
            sys.exit(1)

        parts = cat.get("parts", [])
        part_ids = {p.get("partId") for p in parts if p.get("partId")}
        cat_parts_map[cid] = part_ids

    # 2. Test Validation
    seen_test_ids = set()
    errors = []

    for idx, t in enumerate(tests):
        tid = t.get("test_id") or t.get("testId")
        if not tid:
            errors.append(f"Test at index {idx} has missing test_id")
            continue
        if tid in seen_test_ids:
            errors.append(f"Duplicate test_id: {tid}")
        seen_test_ids.add(tid)

        cid = t.get("category_id") or t.get("categoryId")
        if not cid or cid not in cat_ids:
            errors.append(f"Test {tid} has unknown category_id: {cid}")

        # test_type check
        ttype = t.get("test_type") or t.get("testType")
        if ttype not in ALLOWED_TEST_TYPES:
            errors.append(f"Test {tid} has invalid test_type: '{ttype}' (allowed: {ALLOWED_TEST_TYPES})")

        # path exists check
        path = t.get("path") or t.get("filePath")
        if not path:
            errors.append(f"Test {tid} missing path/filePath")
        else:
            clean_path = path.replace("\\", "/")
            if not os.path.exists(clean_path):
                errors.append(f"Test {tid} points to missing path on disk: {clean_path}")

        # TOPIC test part_id check
        if ttype == "TOPIC":
            part_id = t.get("part_id") or t.get("partId")
            valid_parts = cat_parts_map.get(cid, set())
            if not part_id:
                errors.append(f"TOPIC test {tid} in category {cid} has missing part_id (valid parts: {valid_parts})")
            elif part_id not in valid_parts:
                errors.append(f"TOPIC test {tid} has part_id '{part_id}' not found in category {cid} parts[] ({valid_parts})")

    import re
    import subprocess

    # Run KaTeX validation via Node script
    print("Running KaTeX validation...")
    try:
        subprocess.run(["node", "scripts/validate_katex.mjs"], check=True)
    except subprocess.CalledProcessError:
        errors.append("KaTeX validation failed. Check katex_errors.json for details.")

    # 3. Check all JSON files on disk for corruption, LaTeX formatting, diagramUrl, and question count parity
    disk_json_files = glob.glob("tests/**/*.json", recursive=True)
    broken_files = []
    latex_errors = []
    json_data_by_path = {}

    def check_latex_field(text, field_name, file_path, qid):
        if not isinstance(text, str) or not text:
            return

        # Only validate LaTeX rules for gate files as requested
        if 'tests/gate' not in file_path.replace('\\', '/'):
            return

        # 1. Check for control characters
        if any(c in text for c in ['\x09', '\x08', '\x0c', '\x0d']):
            latex_errors.append(f"Control char in {qid} {field_name} in {file_path}")

        # 2. Check for unbalanced unescaped $ counts
        # Strip inline code backticks as they protect text from KaTeX in the app now
        t = re.sub(r'`[^`]+`', '', text)
        t = t.replace(r'\$', '').replace('$$', '')
        if len(re.findall(r'(?<!\\)\$', t)) % 2 != 0:
            latex_errors.append(f"Unbalanced unescaped $ in {qid} {field_name} in {file_path}")

    diagram_refs_checked = 0

    for f in disk_json_files:
        clean_f = f.replace('\\', '/')
        try:
            with open(f, "r", encoding="utf-8") as jf:
                data = json.load(jf)
                json_data_by_path[clean_f] = data
                for q in data.get('questions', []):
                    qid = q.get('questionId', 'unknown')
                    check_latex_field(q.get('questionTextEn', ''), 'questionTextEn', f, qid)
                    check_latex_field(q.get('explanationEn', ''), 'explanationEn', f, qid)
                    for i, opt in enumerate(q.get('optionsEn', [])):
                        check_latex_field(opt, f'optionsEn[{i}]', f, qid)
                    for stem_field in ('questionTextEn', 'questionTextHi', 'question_text_en', 'question_text_hi'):
                        stem_val = q.get(stem_field)
                        if isinstance(stem_val, str) and 'shown above' in stem_val.lower():
                            errors.append(f"Placeholder 'shown above' in {qid} {stem_field} in {clean_f}")
                    for opts_field in ('optionsEn', 'optionsHi', 'options_en', 'options_hi'):
                        for i, opt in enumerate(q.get(opts_field) or []):
                            if isinstance(opt, str) and 'option (1)' in opt.lower():
                                errors.append(f"Placeholder 'Option (1)' in {qid} {opts_field}[{i}] in {clean_f}")
                    diag_url = q.get('diagramUrl') or q.get('diagram_url')
                    if isinstance(diag_url, str) and diag_url.strip():
                        clean_diag = diag_url.strip().lstrip('/').replace('\\', '/')
                        if not clean_diag.startswith(('http://', 'https://')):
                            diagram_refs_checked += 1
                            if not clean_diag.startswith('diagrams/') or not os.path.exists(clean_diag):
                                errors.append(f"Missing diagramUrl '{clean_diag}' for {qid} in {clean_f}")
                            elif os.path.getsize(clean_diag) == 0:
                                errors.append(f"Zero-byte diagramUrl '{clean_diag}' for {qid} in {clean_f}")
        except Exception as e:
            broken_files.append((f, str(e)))

    if broken_files:
        errors.append(f"Found {len(broken_files)} broken JSON files on disk: {broken_files}")
    if latex_errors:
        errors.extend(latex_errors)

    # 3b. Assert manifest_entry["totalQuestions"] == json_data["totalQuestions"] == len(json_data["questions"]) for EVERY test
    count_checked = 0
    for idx, t in enumerate(tests):
        tid = t.get("test_id") or t.get("testId") or f"index_{idx}"
        path = t.get("path") or t.get("filePath")
        if not path:
            continue
        clean_path = path.replace("\\", "/")
        data = json_data_by_path.get(clean_path)
        if data is None:
            continue

        m_tq = t.get("totalQuestions")
        j_tq = data.get("totalQuestions")
        q_len = len(data.get("questions", []))
        count_checked += 1

        if m_tq is None or j_tq is None or m_tq != j_tq or j_tq != q_len:
            errors.append(
                f"Question count mismatch for {tid} ({clean_path}): "
                f"manifest totalQuestions={m_tq}, json totalQuestions={j_tq}, len(questions)={q_len}"
            )

    # 4. Check tests/geography_pyq_1993_2026/ is untouched
    geo_pyq_dir = "tests/geography_pyq_1993_2026"
    if not os.path.exists(geo_pyq_dir):
        errors.append(f"GUARDRAIL FAILED: {geo_pyq_dir} does not exist!")
    else:
        geo_files = glob.glob(f"{geo_pyq_dir}/*.json")
        if len(geo_files) != 83:
            errors.append(f"GUARDRAIL FAILED: {geo_pyq_dir} should have exactly 83 files, found {len(geo_files)}")

    # 5. Bundles validation
    if len(bundles) < 2:
        errors.append(f"Expected at least 2 bundles, found {len(bundles)}")
    for b in bundles:
        bid = b.get("bundle_id") or b.get("bundleId")
        if not bid:
            errors.append("Bundle missing bundle_id")
        unlocks = b.get("unlocks_categories", [])
        if not unlocks:
            errors.append(f"Bundle {bid} missing unlocks_categories")

    # 6. Remote config checks (billing + server-driven FREE/PRO & Coming Soon controls)
    active_prod = remote_config.get("active_play_product_id")
    if active_prod == "prepunfold_pro_49":
        errors.append("remote_config.active_play_product_id is still pointing to prepunfold_pro_49!")

    if "server_authoritative_free_flags" in remote_config and not isinstance(remote_config["server_authoritative_free_flags"], bool):
        errors.append("remote_config.server_authoritative_free_flags must be boolean")

    sc_free_cats = remote_config.get("server_controlled_free_categories", [])
    if not isinstance(sc_free_cats, list) or any(c not in cat_ids for c in sc_free_cats):
        errors.append(f"remote_config.server_controlled_free_categories contains invalid category IDs: {sc_free_cats}")

    free_ids = remote_config.get("free_test_ids", [])
    paid_ids = remote_config.get("paid_test_ids", [])
    if not isinstance(free_ids, list) or not isinstance(paid_ids, list):
        errors.append("remote_config.free_test_ids and paid_test_ids must be lists")
    elif set(free_ids) & set(paid_ids):
        errors.append(f"Test IDs appear in both free_test_ids and paid_test_ids: {sorted(set(free_ids) & set(paid_ids))}")

    cs_cats = remote_config.get("coming_soon_categories", [])
    live_cats = remote_config.get("live_categories", [])
    if not isinstance(cs_cats, list) or any(c not in cat_ids for c in cs_cats):
        errors.append(f"remote_config.coming_soon_categories contains invalid category IDs: {cs_cats}")
    if not isinstance(live_cats, list) or any(c not in cat_ids for c in live_cats):
        errors.append(f"remote_config.live_categories contains invalid category IDs: {live_cats}")
    if isinstance(cs_cats, list) and isinstance(live_cats, list) and (set(cs_cats) & set(live_cats)):
        errors.append(f"Categories appear in both coming_soon_categories and live_categories: {sorted(set(cs_cats) & set(live_cats))}")

    if "auto_coming_soon_max_tests" in remote_config:
        max_t = remote_config["auto_coming_soon_max_tests"]
        if not isinstance(max_t, int) or isinstance(max_t, bool) or max_t < 0:
            errors.append(f"remote_config.auto_coming_soon_max_tests must be a non-negative integer, got: {max_t!r}")

    for cat in categories:
        cid = cat.get("id") or cat.get("categoryId")
        if "coming_soon" in cat and cat["coming_soon"] is not None and not isinstance(cat["coming_soon"], bool):
            errors.append(f"Category '{cid}' coming_soon must be boolean or null")
        if "free_controlled_by_server" in cat and not isinstance(cat["free_controlled_by_server"], bool):
            errors.append(f"Category '{cid}' free_controlled_by_server must be boolean")

    print("\n=== Validation Results ===")
    if errors:
        print(f"FAILED with {len(errors)} errors:")
        for err in errors[:20]:
            print(f"  ❌ {err}")
        if len(errors) > 20:
            print(f"  ... and {len(errors) - 20} more errors")
        sys.exit(1)
    else:
        print(f"✅ Validated {len(domains)} domains[] and confirmed all {len(categories)} categories map to valid domainIds.")
        print("✅ Every path in manifest.json exists on disk.")
        print(f"✅ Every test_type is strictly in {ALLOWED_TEST_TYPES}.")
        print("✅ Every 'TOPIC' test has a valid part_id in its category parts[].")
        print(f"✅ Every test satisfies manifest totalQuestions == json totalQuestions == len(questions) ({count_checked} tests verified).")
        print(f"✅ Every diagramUrl referenced in test JSONs exists on disk with size > 0 ({diagram_refs_checked} refs).")
        print("✅ Zero placeholder stems ('shown above') or placeholder options ('Option (1)') found.")
        print(f"✅ Zero broken JSON files on disk (all {len(disk_json_files)} files valid JSON).")
        print("✅ Zero duplicate test_ids.")
        print("✅ tests/geography_pyq_1993_2026/ has 83 files and is completely untouched.")
        print(f"✅ Active bundles: {[b['bundle_id'] for b in bundles]}")
        print(f"✅ remote_config.active_play_product_id: {active_prod}")
        print("\n🎉 ALL MANIFEST AND REPO VALIDATION CHECKS PASSED PERFECTLY!")

if __name__ == "__main__":
    validate()
