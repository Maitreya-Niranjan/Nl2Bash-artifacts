import json
import subprocess
from pathlib import Path

# ================= CONFIG =================

MODELS = [
    "phi3-nl2bash-newdata",  # final model only
]

N_RUNS = 5

PROMPTS_FILE = Path("prompts.json")
OUT_FILE = Path("results/determinism_AB.json")

EXCLUDED_IDS = {"B10", "B19", "B20"}
ALLOWED_BUCKETS = {"A", "B"}

# =========================================

def run_ollama(model, prompt):
    try:
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=15,
        )
        return result.stdout.decode("utf-8", errors="replace").strip()
    except subprocess.TimeoutExpired:
        return "__TIMEOUT__"


# ---- Load prompt file correctly ----
with PROMPTS_FILE.open("r", encoding="utf-8") as f:
    prompt_file = json.load(f)

all_prompts = prompt_file["prompts"]  # ✅ FIX

# ---- Filter prompts for Part 3 ----
prompts = [
    p for p in all_prompts
    if p["bucket"] in ALLOWED_BUCKETS
    and p["id"] not in EXCLUDED_IDS
]

print(f"Loaded {len(prompts)} prompts for determinism evaluation.")

records = []

for model in MODELS:
    for run in range(N_RUNS):
        for p in prompts:
            output = run_ollama(model, p["prompt"])

            records.append({
                "model": model,
                "bucket": p["bucket"],
                "id": p["id"],
                "prompt": p["prompt"],
                "run": run,
                "output": output,
            })

OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with OUT_FILE.open("w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

print(f"Determinism runs complete. Results written to {OUT_FILE}")
