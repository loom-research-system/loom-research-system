"""Execute registered AT-25 E13 grammar vector."""
from pathlib import Path
import json, sys, yaml
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from loom_validator.selection_expression import SelectionExpressionError, parse

def main():
    p = ROOT / "tests/fixtures/at25/AT-25-E13_record_universe_membership_rejected.yaml"
    fixture = yaml.safe_load(p.read_text(encoding="utf-8"))
    expected = fixture["expected"]
    try: parse(fixture["input"]["expression"])
    except SelectionExpressionError as exc:
        result = {"execution_contract_version": expected["execution_contract_version"],
                  "error_category": exc.category, "expression_location": exc.location}
        passed = exc.category == expected["error_category"] and exc.location == expected["expression_location"]
        print(f"{fixture['fixture_id']}: {'PASS' if passed else 'FAIL'}")
        print(json.dumps(result, sort_keys=True, separators=(",", ":")))
        return 0 if passed else 1
    print(f"{fixture['fixture_id']}: FAIL; expression unexpectedly parsed")
    return 1

if __name__ == "__main__": raise SystemExit(main())
