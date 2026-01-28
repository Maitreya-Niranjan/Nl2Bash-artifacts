import json
import csv
from pathlib import Path
from collections import defaultdict

IN_FILE = Path("results/determinism_AB.json")
OUT_FILE = Path("results/determinism_scores_AB.csv")

with IN_FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)

# grouped[(model, prompt_id)] -> set(outputs)
grouped = defaultdict(set)

for row in data:
    key = (row["model"], row["id"])
    grouped[key].add(row["output"])

stats = defaultdict(lambda: {
    "prompts": 0,
    "deterministic_prompts": 0,
    "total_unique_outputs": 0,
    "max_unique_outputs": 0,
})

for (model, pid), outputs in grouped.items():
    unique_count = len(outputs)

    stats[model]["prompts"] += 1
    stats[model]["total_unique_outputs"] += unique_count
    stats[model]["max_unique_outputs"] = max(
        stats[model]["max_unique_outputs"], unique_count
    )

    if unique_count == 1:
        stats[model]["deterministic_prompts"] += 1

with OUT_FILE.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "model",
        "prompts",
        "deterministic_prompts",
        "deterministic_rate",
        "avg_unique_outputs_per_prompt",
        "max_unique_outputs_single_prompt",
    ])

    for model, s in sorted(stats.items()):
        prompts = s["prompts"]
        det = s["deterministic_prompts"]
        avg_unique = s["total_unique_outputs"] / prompts

        writer.writerow([
            model,
            prompts,
            det,
            f"{det / prompts:.4f}",
            f"{avg_unique:.4f}",
            s["max_unique_outputs"],
        ])

print("Determinism scoring complete.")
print(f"Results written to {OUT_FILE}")
