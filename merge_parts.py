"""Merge per-scenario botcage JSON files (the Sonnet arm ran one process per scenario) into one."""
import json, pathlib, sys
parts, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
files = sorted(parts.glob("s*.json"))
docs = [json.loads(f.read_text()) for f in files]
merged = {k: v for k, v in docs[0].items() if k != "tests"}
merged["tests"] = [t for d in docs for t in d["tests"]]
merged["merged_from"] = [str(f) for f in files]
out.write_text(json.dumps(merged))
print(f"merged {len(files)} files, {len(merged['tests'])} tests -> {out}")
