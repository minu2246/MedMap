import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEAM_ROOT = Path(os.environ.get("MEDMAP_TEAM_ROOT", ROOT)).resolve()
sys.path.insert(0, str(TEAM_ROOT / "demo"))
from medmap_demo.speech.public_demo87 import run  # noqa: E402

cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))["doctor"]
rows = []
for case in cases:
    try:
        result = run(case["text"])
        judgments = result.get("understood", {}).get("judgments", [])
        disease_ok = any(d == case["disease"] for d, _ in judgments)
        stage_ok = any(d == case["disease"] and s == case["stage"] for d, s in judgments)
        rows.append({"id": case["id"], "text": case["text"], "expected": [case["disease"], case["stage"]],
                     "actual": judgments, "disease_ok": disease_ok, "stage_ok": stage_ok,
                     "status": result.get("status"), "ms": result.get("ms")})
    except Exception as exc:
        rows.append({"id": case["id"], "error": repr(exc), "disease_ok": False, "stage_ok": False})
out = {"source": "KYU-SW/Medmap main a26048d87d541ada8af43f165161f22a93dc6fd0",
       "n": len(rows), "disease_pass": sum(x["disease_ok"] for x in rows),
       "disease_stage_pass": sum(x["stage_ok"] for x in rows), "rows": rows}
(Path(__file__).parent / "doctor_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"disease {out['disease_pass']}/{out['n']}, disease+stage {out['disease_stage_pass']}/{out['n']}")

