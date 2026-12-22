"""Emit deterministic outcomes from the Python reference engine for cross-engine comparison."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from loom_validator.selection_expression import SelectionExpressionError, evaluate_expression

FIXTURE = Path("tests/fixtures/at25/AT-25-E01-E12_owner_authorized_reconstruction.json")
fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
outcomes = []
for vector in fixture["vectors"]:
    for index, check in enumerate(vector["checks"]):
        try:
            result = evaluate_expression(check["expression"], check["snapshot"])
            outcome = {"vector": vector["id"], "index": index, "result": result}
        except SelectionExpressionError as exc:
            outcome = {
                "vector": vector["id"],
                "index": index,
                "error": exc.category,
                "location": exc.location,
            }
        outcomes.append(outcome)
print(json.dumps(outcomes, ensure_ascii=False, separators=(",", ":")))
