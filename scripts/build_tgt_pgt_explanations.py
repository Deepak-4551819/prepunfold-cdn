import json
import re

with open('scripts/unique_stubs_666.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

# Load existing clean curated explanations from repair_tgt_pgt_batch.py
from repair_tgt_pgt_batch import CURATED_EXPLANATIONS

print(f"Loaded {len(CURATED_EXPLANATIONS)} curated explanations from repair_tgt_pgt_batch.py")
