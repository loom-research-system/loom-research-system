import json
import unittest
from pathlib import Path

from loom_validator.selection_expression import (
    SelectionExpressionError,
    evaluate_expression,
    parse,
    tokenize,
)


class SelectionExpressionContractTests(unittest.TestCase):
    def assert_error(self, expression, snapshot, category, location=None):
        with self.assertRaises(SelectionExpressionError) as caught:
            evaluate_expression(expression, snapshot)
        self.assertEqual(caught.exception.category, category)
        if location is not None:
            self.assertEqual(caught.exception.location, location)


    def test_owner_authorized_at25_e01_e12_reconstruction_vectors(self):
        fixture_path = (
            Path(__file__).parent
            / "fixtures"
            / "at25"
            / "AT-25-E01-E12_owner_authorized_reconstruction.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["suite_status"], "newly_authored_owner_authorized_reconstruction")
        self.assertFalse(fixture["historical_reconstruction"])
        self.assertEqual(len(fixture["vectors"]), 12)
        for vector in fixture["vectors"]:
            with self.subTest(vector=vector["id"]):
                for check in vector["checks"]:
                    with self.subTest(expression=check["expression"]):
                        if "expected_error" in check:
                            with self.assertRaises(SelectionExpressionError) as caught:
                                evaluate_expression(check["expression"], check["snapshot"])
                            self.assertEqual(caught.exception.category, check["expected_error"])
                        else:
                            self.assertEqual(
                                evaluate_expression(check["expression"], check["snapshot"]),
                                check["expected_result"],
                            )

    def test_field_paths_and_parentheses(self):
        self.assertTrue(evaluate_expression("record.status == \"ready\"", {
            "record": {"status": "ready"}
        }))
        self.assertTrue(evaluate_expression("(enabled == true)", {"enabled": True}))

    def test_boolean_literals_and_unary_not(self):
        self.assertTrue(evaluate_expression("true", {}))
        self.assertTrue(evaluate_expression("not false", {}))
        self.assertTrue(evaluate_expression("not (disabled or false)", {"disabled": False}))

    def test_all_comparison_operators(self):
        cases = [
            ("n == 3", True), ("n != 4", True), ("n < 4", True),
            ("n <= 3", True), ("n > 2", True), ("n >= 3", True),
        ]
        for expression, expected in cases:
            with self.subTest(expression=expression):
                self.assertEqual(evaluate_expression(expression, {"n": 3}), expected)

    def test_literal_and_typed_collection_membership(self):
        self.assertTrue(evaluate_expression("x in {\"a\", \"b\"}", {"x": "a"}))
        self.assertTrue(evaluate_expression("x in values", {"x": 2, "values": [1, 2]}))
        self.assertTrue(evaluate_expression("x in nullable{1, null}", {"x": None}))

    def test_boolean_precedence_and_left_associativity(self):
        self.assertTrue(evaluate_expression("a or b and c", {
            "a": False, "b": True, "c": True
        }))
        self.assertFalse(evaluate_expression("(a or b) and c", {
            "a": False, "b": True, "c": False
        }))
        self.assertFalse(evaluate_expression("a or b or c", {
            "a": False, "b": False, "c": False
        }))

    def test_quantifier_productions_and_empty_collection_identities(self):
        self.assertTrue(evaluate_expression("every(rows, active == true)", {"rows": []}))
        self.assertFalse(evaluate_expression("exists(rows, active == true)", {"rows": []}))
        self.assertTrue(evaluate_expression(
            "every(rows, active == true)",
            {"rows": [{"id": "b", "active": True}, {"id": "a", "active": True}]},
        ))
        self.assertTrue(evaluate_expression(
            "exists(rows, active == true)",
            {"rows": [{"id": "b", "active": True}, {"id": "a", "active": False}]},
        ))

    def test_quantifier_errors_use_sorted_record_order(self):
        # Input order is z then a; canonical order is a then z.
        self.assert_error(
            "every(rows, value == 1)",
            {"rows": [{"id": "z", "value": "wrong"}, {"id": "a"}]},
            "MISSING_FIELD",
        )

    def test_record_universe_target_location_is_target_start(self):
        self.assert_error(
            '"CLM-FLINT-001" in record_universe',
            {},
            "INVALID_MEMBERSHIP_TARGET",
            19,
        )
        self.assert_error(
            '"x" in record_universe',
            {},
            "INVALID_MEMBERSHIP_TARGET",
            7,
        )

    def test_missing_null_and_ordered_comparison_are_distinct(self):
        self.assert_error("missing == null", {}, "MISSING_FIELD")
        self.assertTrue(evaluate_expression("value == null", {"value": None}))
        self.assert_error("value < 1", {"value": None}, "NULL_ORDERED_COMPARISON")

    def test_invalid_collection_and_type_mismatch(self):
        self.assert_error("x in values", {"x": 1, "values": "123"}, "INVALID_MEMBERSHIP_TARGET")
        self.assert_error("x in values", {"x": 1, "values": [1, "1"]}, "TYPE_MISMATCH")
        self.assert_error("x == 1", {"x": True}, "TYPE_MISMATCH")
        self.assert_error("x == y", {"x": [1], "y": [1]}, "TYPE_MISMATCH")
        self.assert_error("x == y", {"x": {"a": 1}, "y": {"a": 1}}, "TYPE_MISMATCH")
        self.assertTrue(evaluate_expression("x == y", {"x": None, "y": None}))

    def test_invalid_sets_and_nested_quantifiers(self):
        for expression in ("x in {}", "x in {1, 1}", 'x in {1, "1"}', "x in {null}"):
            with self.subTest(expression=expression):
                with self.assertRaises(SelectionExpressionError):
                    evaluate_expression(expression, {"x": 1})
        with self.assertRaises(SelectionExpressionError) as caught:
            parse("every(rows, exists(children, active == true))")
        self.assertEqual(caught.exception.category, "QUANTIFIER_NESTED")

    def test_json_strings_reject_unpaired_surrogates(self):
        for expression in ('"\\ud800"', '"\\udfff"'):
            with self.subTest(expression=expression):
                with self.assertRaises(SelectionExpressionError) as caught:
                    parse(expression)
                self.assertEqual(caught.exception.category, "PARSE_INVALID_ESCAPE")
                self.assertEqual(caught.exception.location, 0)
        # A valid UTF-16 surrogate pair decodes to one Unicode scalar.
        self.assertTrue(evaluate_expression('"\\ud83d\\ude00" == "😀"', {}))

    def test_lexer_offsets_and_malformed_expressions(self):
        tokens = tokenize('name == "é"')
        string_token = next(token for token in tokens if token.kind == "LITERAL")
        self.assertEqual(string_token.start, 8)
        self.assertEqual(string_token.value, "é")
        for expression in ("x = 1", "x + 1 == 2", "every(rows, active == true", "x == 1 trailing"):
            with self.subTest(expression=expression):
                with self.assertRaises(SelectionExpressionError):
                    parse(expression)

    def test_boolean_operators_are_strict_not_short_circuiting(self):
        self.assert_error("false and absent == 1", {}, "MISSING_FIELD")
        self.assert_error("true or absent == 1", {}, "MISSING_FIELD")


if __name__ == "__main__":
    unittest.main()
