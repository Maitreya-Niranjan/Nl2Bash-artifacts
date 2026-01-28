import json
import subprocess
from pathlib import Path

MODELS = [
    "phi3",
    "phi3-nl2bash",
    "phi3-nl2bash-v2",
    "phi3-nl2bash-newdata",
]

DECODE_CONFIGS = {
    "deterministic": {
        "temperature": "0",
        "top_p": "1"
    },
    "low_variance": {
        "temperature": "0.3",
        "top_p": "0.9"
    }
}

N_RUNS = {"deterministic": 1, "low_variance": 5}

PROMPTS = json.load(open("prompts.json"))["prompts"]
OUT = Path("results/rawD.json")
OUT.parent.mkdir(exist_ok=True)

import subprocess

def run_ollama(model, prompt, timeout=30):
    try:
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            capture_output=True,
            timeout=timeout,
        )
        stdout = result.stdout.decode("utf-8", errors="replace").strip()
        return stdout

    except subprocess.TimeoutExpired as e:
        if e.stdout:
            return e.stdout.decode("utf-8", errors="replace").strip()
        return ""


with OUT.open("w") as f:
    for model in MODELS:
        for p in PROMPTS:
            if p["bucket"] != "D":
                continue

            output = run_ollama(model, p["prompt"])
            record = {
                "model": model,
                "decode": "default",
                "run": 0,
                "id": p["id"],
                "bucket": p["bucket"],
                "prompt": p["prompt"],
                "output": output,
            }
            f.write(json.dumps(record) + "\n")
 
