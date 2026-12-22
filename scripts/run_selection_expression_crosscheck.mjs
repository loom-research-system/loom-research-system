import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { evaluateExpression, ExpressionFault } from "../conformance/selection_expression_independent.mjs";

const fixture = JSON.parse(readFileSync("tests/fixtures/at25/AT-25-E01-E12_owner_authorized_reconstruction.json", "utf8"));
const py = spawnSync("python", ["scripts/selection_expression_python_oracle.py"], {encoding:"utf8"});
if (py.status !== 0) {
  process.stderr.write(py.stderr || "Python oracle failed\n");
  process.exit(2);
}
const oracle = JSON.parse(py.stdout);
let cursor = 0;
let checks = 0;
for (const vector of fixture.vectors) {
  for (let i=0; i<vector.checks.length; i++) {
    const check = vector.checks[i];
    let actual;
    try {
      actual = {vector:vector.id,index:i,result:evaluateExpression(check.expression,check.snapshot)};
    } catch (error) {
      if (!(error instanceof ExpressionFault)) throw error;
      actual = {vector:vector.id,index:i,error:error.category,location:error.location};
    }
    const expected = oracle[cursor++];
    if (!expected || JSON.stringify(actual)!==JSON.stringify(expected)) {
      console.error("Cross-engine divergence:", {vector:vector.id,index:i,python:expected,javascript:actual,expression:check.expression});
      process.exit(1);
    }
    if ("expected_error" in check) {
      if (actual.error!==check.expected_error) throw new Error(vector.id+"["+i+"] expected "+check.expected_error+", got "+actual.error);
    } else if (actual.result!==check.expected_result) {
      throw new Error(vector.id+"["+i+"] expected "+check.expected_result+", got "+actual.result);
    }
    checks++;
  }
}
const e13Text = readFileSync("tests/fixtures/at25/AT-25-E13_record_universe_membership_rejected.yaml", "utf8");
const e13Match = e13Text.match(/^\s+expression:\s+'(.*)'\s*$/m);
if (!e13Match) throw new Error("Could not read E13 expression from its YAML fixture");
let e13Actual;
try {
  e13Actual = {vector:"AT-25-E13",index:0,result:evaluateExpression(e13Match[1],{})};
} catch (error) {
  if (!(error instanceof ExpressionFault)) throw error;
  e13Actual = {vector:"AT-25-E13",index:0,error:error.category,location:error.location};
}
const e13Expected = oracle[cursor++];
if (!e13Expected || JSON.stringify(e13Actual)!==JSON.stringify(e13Expected)) {
  console.error("E13 cross-engine divergence:", {python:e13Expected,javascript:e13Actual});
  process.exit(1);
}
if (e13Actual.error!=="INVALID_MEMBERSHIP_TARGET" || e13Actual.location!==19) {
  throw new Error("E13 did not preserve INVALID_MEMBERSHIP_TARGET at location 19");
}
checks++;
if (cursor!==oracle.length) throw new Error("Python oracle emitted "+(oracle.length-cursor)+" extra outcomes");
console.log("Independent JavaScript/Python cross-check: PASS ("+fixture.vectors.length+" reconstructed vectors + E13, "+checks+" checks; result/error category/location identical).");
