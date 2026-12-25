"""Checks every result file against results/checksums_sha256.json. Usage: python verify.py"""
import hashlib, json, pathlib, sys
root = pathlib.Path(__file__).parent / "results"
man = json.loads((root / "checksums_sha256.json").read_text())
bad = [f for f, h in man.items() if not (root / f).is_file() or hashlib.sha256((root / f).read_bytes()).hexdigest() != h]
print(f"{len(man) - len(bad)}/{len(man)} files verified"); [print("PROBLEM:", f) for f in bad]
sys.exit(bool(bad))
