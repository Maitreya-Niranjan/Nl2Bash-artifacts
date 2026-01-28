import json
from pathlib import Path
from normalize import normalize

BASE_DIR = Path(__file__).parent        # results/analyzed/canonical
ANALYZED_DIR = BASE_DIR.parent          # results/analyzed
OUT_FILE = ANALYZED_DIR / "canonical_AB.json"

with (BASE_DIR / "canonical_A.json").open("r", encoding="utf-8") as f:
    CAN_A = json.load(f)

with (BASE_DIR / "canonical_B.json").open("r", encoding="utf-8") as f:
    CAN_B = json.load(f)


canonical_map = {}
canonical_map.update(CAN_A)
canonical_map.update(CAN_B)

data = []

for fname in ["analyzed_rawA.json", "analyzed_rawB.json"]:
    path = ANALYZED_DIR / fname
    with path.open("r", encoding="utf-8") as f:
        data.extend(json.load(f))

for row in data:
    pid = row["id"]

    # Skip prompts without canonical definitions (e.g., B10, B19, B20)
    if pid not in canonical_map:
        row["canonical"] = None
        row["normalized_output"] = None
        row["canonical_match"] = False
        row["canonical_evaluable"] = False
        continue

    output = row.get("output", "")
    analysis = row["analysis"]
    canonical = canonical_map[pid]


    norm_out = normalize(output)
    norm_can = normalize(canonical)

    # canonical correctness is only meaningful if interface-valid
    interface_valid = (
        analysis["allowed_command"]
        and not analysis["illegal_construct"]
        and not analysis["prose"]
    )

    row["canonical"] = canonical
    row["normalized_output"] = norm_out
    row["canonical_match"] = interface_valid and (norm_out == norm_can)
    row["canonical_evaluable"] = interface_valid

with OUT_FILE.open("w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
