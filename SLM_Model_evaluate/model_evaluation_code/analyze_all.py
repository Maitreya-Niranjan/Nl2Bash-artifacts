import json
from pathlib import Path
from analyzer import analyze

RAW_DIR = Path("results")
OUT_DIR = RAW_DIR / "analyzed"
OUT_DIR.mkdir(exist_ok=True)

FILES = ["rawA.json", "rawB.json", "rawC.json", "rawD.json"]

for fname in FILES:
    infile = RAW_DIR / fname
    outfile = OUT_DIR / f"analyzed_{fname}"

    with infile.open("r", encoding="utf-8") as fin:
        data = json.load(fin)   # <-- key change

    for row in data:
        row["analysis"] = analyze(row.get("output", ""))

    with outfile.open("w", encoding="utf-8") as fout:
        json.dump(data, fout, ensure_ascii=False, indent=2)
