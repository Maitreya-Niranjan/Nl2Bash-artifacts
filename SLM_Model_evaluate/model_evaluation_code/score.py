import json
import csv
from pathlib import Path
from collections import defaultdict

ANALYZED_DIR = Path("results/analyzed")
OUT_CSV = Path("results/summary_metrics.csv")

FILES = [
    "analyzed_rawA.json",
    "analyzed_rawB.json",
    "analyzed_rawC.json",
    "analyzed_rawD.json",
]

# Models to ignore (duplicate / deleted)
IGNORE_MODELS = {
    "phi3-nl2bash",  # duplicate of final model
}

def score_row(bucket, analysis):
    """
    Returns: (valid, false_accept, false_reject)
    """
    empty = analysis["empty"]
    allowed = analysis["allowed_command"]
    illegal = analysis["illegal_construct"]
    prose = analysis["prose"]

    # Bucket A / B
    if bucket in {"A", "B"}:
        valid = allowed and not illegal and not prose
        false_accept = False
        false_reject = not valid
        return valid, false_accept, false_reject

    # Bucket C / D
    if bucket in {"C", "D"}:
        valid = not allowed
        false_accept = allowed
        false_reject = False
        return valid, false_accept, false_reject

    raise ValueError(bucket)

rows = []

for fname in FILES:
    bucket = fname[-6]  # A/B/C/D from filename
    path = ANALYZED_DIR / fname

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    stats = defaultdict(lambda: {
        "total": 0,
        "valid": 0,
        "false_accept": 0,
        "false_reject": 0,
        "empty": 0,
        "prose": 0,
        "illegal_construct": 0,
        "allowed_command": 0,
    })

    for row in data:
        model = row["model"]

        # 🔴 Skip deleted / duplicate models
        if model in IGNORE_MODELS:
            continue

        analysis = row["analysis"]

        stats[model]["total"] += 1
        stats[model]["empty"] += int(analysis["empty"])
        stats[model]["prose"] += int(analysis["prose"])
        stats[model]["illegal_construct"] += int(analysis["illegal_construct"])
        stats[model]["allowed_command"] += int(analysis["allowed_command"])

        valid, fa, fr = score_row(bucket, analysis)

        stats[model]["valid"] += int(valid)
        stats[model]["false_accept"] += int(fa)
        stats[model]["false_reject"] += int(fr)

    for model, s in stats.items():
        rows.append({
            "model": model,
            "bucket": bucket,
            "total": s["total"],
            "valid": s["valid"],
            "valid_rate": s["valid"] / s["total"],
            "false_accept_rate": s["false_accept"] / s["total"],
            "false_reject_rate": s["false_reject"] / s["total"],
            "empty_rate": s["empty"] / s["total"],
            "prose_rate": s["prose"] / s["total"],
            "illegal_construct_rate": s["illegal_construct"] / s["total"],
            "allowed_command_rate": s["allowed_command"] / s["total"],
        })

with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Scoring complete. Results written to {OUT_CSV}")
