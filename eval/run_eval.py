import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from agent import run_agent

def main():
    golden_path = ROOT / "eval" / "golden_set.json"
    with open(golden_path, "r", encoding="utf-8-sig") as f:
        tests = json.load(f)

    passed = 0
    for idx, t in enumerate(tests):
        start = time.time()
        try:
            res = run_agent(t["question"])
            answer = res["answer"] or ""
            ok = any(token in answer for token in t["must_contain"])
            status = "PASS" if ok else "FAIL"
            if ok:
                passed += 1
        except Exception as e:
            answer = f"ERROR: {e}"
            status = "ERROR"
        elapsed = round(time.time() - start, 2)
        print(f"[{status}] {t['id']} ({elapsed}s) - {t['question']}")
        if status != "PASS":
            print(f"   Expected one of: {t['must_contain']}")
        if idx < len(tests) - 1:
            time.sleep(15)  # Respect free-tier requests-per-minute limit

    total = len(tests)
    pct = round((passed / total) * 100, 1) if total else 0
    print(f"\nEvaluation Summary: {passed}/{total} passed ({pct}%)")

if __name__ == "__main__":
    main()
