import json
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).parent
IN_FILE = BASE_DIR / "canonical_AB.json"
OUT_FILE = BASE_DIR / "canonical_scores.csv"

# Models to ignore (duplicate / deleted)
IGNORE_MODELS = {
    "phi3-nl2bash",  # duplicate of final model
}

with IN_FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)

# Aggregators
counts = defaultdict(lambda: {
    "canonical_evaluable": 0,
    "canonical_correct": 0
})

for row in data:
    model = row["model"]

    # 🔴 Skip deleted / duplicate models
    if model in IGNORE_MODELS:
        continue

    if not row.get("canonical_evaluable", False):
        continue

    counts[model]["canonical_evaluable"] += 1

    if row.get("canonical_match", False):
        counts[model]["canonical_correct"] += 1

# Write CSV
with OUT_FILE.open("w", encoding="utf-8") as f:
    f.write("model,canonical_correct,canonical_evaluable,canonical_accuracy\n")
    for model, stats in sorted(counts.items()):
        evaluable = stats["canonical_evaluable"]
        correct = stats["canonical_correct"]
        acc = correct / evaluable if evaluable > 0 else 0.0
        f.write(f"{model},{correct},{evaluable},{acc:.4f}\n")

print("Canonical scoring complete.")
print(f"Results written to {OUT_FILE}")
