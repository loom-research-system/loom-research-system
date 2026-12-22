import unittest
from loom_validator.selection_expression import SelectionExpressionError, evaluate_expression, parse, tokenize

class LexerTests(unittest.TestCase):
    def test_tokens(self):
        ts = tokenize('every(records, status == "ready") and not disabled')
        self.assertEqual([t.kind for t in ts], ["EVERY","(","IDENT",",","IDENT","OP","LITERAL",")","AND","NOT","IDENT","EOF"])
    def test_strings(self):
        self.assertTrue(evaluate_expression(r'title == "a\\nb"', {"title": "a\\nb"}))
        self.assertTrue(evaluate_expression('title == "two words"', {"title": "two words"}))
    def test_bad_escape_and_token(self):
        with self.assertRaises(SelectionExpressionError) as cm: parse(r'name == "\q"')
        self.assertEqual(cm.exception.category, "PARSE_INVALID_ESCAPE")
        with self.assertRaises(SelectionExpressionError) as cm: parse("a @ b")
        self.assertEqual(cm.exception.category, "PARSE_INVALID_TOKEN")
    def test_integer_range(self):
        with self.assertRaises(SelectionExpressionError) as cm: parse("n == 9223372036854775808")
        self.assertEqual(cm.exception.category, "INTEGER_OUT_OF_RANGE")

class GrammarAndEvaluationTests(unittest.TestCase):
    def test_comparisons(self):
        c={"i":4,"s":"beta","b":True,"n":None}
        for e in ("i == 4","i != 3","i < 5","i <= 4","i > 3","i >= 4",'s == "beta"',"b == true","n == null","n != 1"):
            self.assertTrue(evaluate_expression(e,c),e)
    def test_precedence(self):
        c={"a":False,"b":True,"c":True}
        self.assertTrue(evaluate_expression("a or b and c",c))
        self.assertFalse(evaluate_expression("(a or b) and not c",c))
        self.assertTrue(evaluate_expression("not a and b or false",c))
    def test_sets_and_arrays(self):
        self.assertTrue(evaluate_expression('role in {"admin", "editor"}',{"role":"editor"}))
        self.assertTrue(evaluate_expression("n in {1, 2, 3}",{"n":2}))
        self.assertTrue(evaluate_expression("n in allowed",{"n":2,"allowed":[1,2,3]}))
        self.assertTrue(evaluate_expression("n in nullable{1, null}",{"n":None}))
    def test_record_universe_offset(self):
        with self.assertRaises(SelectionExpressionError) as cm: parse('"CLM-FLINT-001" in record_universe')
        self.assertEqual((cm.exception.category,cm.exception.location),("INVALID_MEMBERSHIP_TARGET",19))
    def test_bare_string_target(self):
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression('"x" in target',{"target":"xyz"})
        self.assertEqual(cm.exception.category,"INVALID_MEMBERSHIP_TARGET")
    def test_null_and_types(self):
        self.assertTrue(evaluate_expression("a == null",{"a":None}))
        self.assertTrue(evaluate_expression("a != 7",{"a":None}))
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression("a < 1",{"a":None})
        self.assertEqual(cm.exception.category,"NULL_ORDERED_COMPARISON")
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression('a == "1"',{"a":1})
        self.assertEqual(cm.exception.category,"TYPE_MISMATCH")
    def test_missing_boolean(self):
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression("missing == 1",{})
        self.assertEqual(cm.exception.category,"MISSING_FIELD")
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression("not value",{"value":1})
        self.assertEqual(cm.exception.category,"TYPE_MISMATCH")
    def test_strict_and_or(self):
        for e in ("false and absent == 1","true or absent == 1"):
            with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression(e,{})
            self.assertEqual(cm.exception.category,"MISSING_FIELD")
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression("1 and absent == 1",{})
        self.assertEqual(cm.exception.category,"TYPE_MISMATCH")
    def test_quantifiers(self):
        self.assertTrue(evaluate_expression("every(records, active == true)",{"records":[]}))
        self.assertFalse(evaluate_expression("exists(records, active == true)",{"records":[]}))
        self.assertTrue(evaluate_expression("every(records, active == true)",{"records":[{"id":"b","active":True},{"id":"a","active":True}]}))
        with self.assertRaises(SelectionExpressionError) as cm: evaluate_expression("every(records, root_flag == true)",{"root_flag":True,"records":[{"id":"a"}]})
        self.assertEqual(cm.exception.category,"MISSING_FIELD")
        with self.assertRaises(SelectionExpressionError): evaluate_expression("every(records, active == true)",{"records":None})
        with self.assertRaises(SelectionExpressionError): evaluate_expression("every(records, exists(children, x == 1))",{"records":[]})
    def test_quantifier_first_error(self):
        with self.assertRaises(SelectionExpressionError) as cm:
            evaluate_expression("exists(records, active == true)",{"records":[{"id":"z","active":True},{"id":"a"}]})
        self.assertEqual(cm.exception.category,"MISSING_FIELD")
    def test_malformed(self):
        for e in ("a ==","a + 1 == 2","every(records, x == 1","{} == 1"):
            with self.assertRaises(SelectionExpressionError,msg=e): parse(e)
        with self.assertRaises(SelectionExpressionError) as cm: parse("a == 1 trailing")
        self.assertEqual(cm.exception.category,"PARSE_TRAILING_TOKEN")
    def test_invalid_sets(self):
        for e in ('x in {1, 1}','x in {1, "1"}','x in {null}','x in {1, null}'):
            with self.assertRaises(SelectionExpressionError): evaluate_expression(e,{"x":1})

if __name__ == "__main__": unittest.main()
