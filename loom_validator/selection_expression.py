"""Bounded, deterministic SRCVAL-EXEC-1.0 selection-expression engine.
No Python eval/exec and no external runtime dependencies. Offsets are zero-based Unicode-scalar offsets.
"""
from __future__ import annotations
from dataclasses import dataclass
import json, re
from typing import Any

MIN_INT, MAX_INT = -(2**63), 2**63 - 1

@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    start: int
    end: int

@dataclass(frozen=True)
class Node:
    kind: str
    value: Any = None
    children: tuple["Node", ...] = ()
    location: int = 0

class SelectionExpressionError(Exception):
    def __init__(self, category: str, location: int, message: str):
        self.category, self.location, self.message = category, location, message
        super().__init__(f"{category} at {location}: {message}")

_KEYWORDS = {"and", "or", "not", "in", "every", "exists", "true", "false", "null", "nullable"}
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_INT = re.compile(r"-?(?:0|[1-9][0-9]*)")

def tokenize(source: str) -> list[Token]:
    out, i = [], 0
    while i < len(source):
        ch = source[i]
        if ch.isspace():
            i += 1; continue
        if ch == '"':
            try: value, consumed = json.JSONDecoder().raw_decode(source[i:])
            except json.JSONDecodeError as exc:
                raise SelectionExpressionError("PARSE_INVALID_ESCAPE", i + exc.pos, "invalid JSON string literal") from exc
            if not isinstance(value, str):
                raise SelectionExpressionError("PARSE_INVALID_SYNTAX", i, "expected string literal")
            # Python strings can contain lone UTF-16 surrogate code points after
            # decoding JSON escapes. They are not Unicode scalar values and
            # therefore cannot participate in this contract's scalar offsets.
            if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
                raise SelectionExpressionError(
                    "PARSE_INVALID_ESCAPE", i, "string contains an unpaired surrogate"
                )
            out.append(Token("LITERAL", value, i, i + consumed)); i += consumed; continue
        if ch in "(),{}.":
            out.append(Token(ch, ch, i, i + 1)); i += 1; continue
        op = next((x for x in ("==", "!=", "<=", ">=", "<", ">") if source.startswith(x, i)), None)
        if op:
            out.append(Token("OP", op, i, i + len(op))); i += len(op); continue
        m = _INT.match(source, i)
        if m:
            try: value = int(m.group(0))
            except ValueError as exc:
                raise SelectionExpressionError("INTEGER_OUT_OF_RANGE", i, "integer literal outside signed 64-bit range") from exc
            if not MIN_INT <= value <= MAX_INT:
                raise SelectionExpressionError("INTEGER_OUT_OF_RANGE", i, "integer literal outside signed 64-bit range")
            out.append(Token("LITERAL", value, i, m.end())); i = m.end(); continue
        m = _IDENT.match(source, i)
        if m:
            raw = m.group(0)
            if raw in ("true", "false", "null"):
                out.append(Token("LITERAL", {"true": True, "false": False, "null": None}[raw], i, m.end()))
            else: out.append(Token(raw.upper() if raw in _KEYWORDS else "IDENT", raw, i, m.end()))
            i = m.end(); continue
        raise SelectionExpressionError("PARSE_INVALID_TOKEN", i, f"unrecognized character {ch!r}")
    out.append(Token("EOF", None, len(source), len(source)))
    return out

class Parser:
    def __init__(self, source: str): self.tokens, self.i = tokenize(source), 0
    @property
    def tok(self): return self.tokens[self.i]
    def take(self, kind):
        if self.tok.kind != kind:
            raise SelectionExpressionError("PARSE_INVALID_SYNTAX", self.tok.start, f"expected {kind}, found {self.tok.kind}")
        t = self.tok; self.i += 1; return t
    def parse(self):
        n = self.parse_or()
        if self.tok.kind != "EOF":
            raise SelectionExpressionError("PARSE_TRAILING_TOKEN", self.tok.start, "trailing token")
        return n
    def parse_or(self):
        n = self.parse_and()
        while self.tok.kind == "OR":
            t = self.take("OR"); n = Node("or", children=(n, self.parse_and()), location=t.start)
        return n
    def parse_and(self):
        n = self.parse_not()
        while self.tok.kind == "AND":
            t = self.take("AND"); n = Node("and", children=(n, self.parse_not()), location=t.start)
        return n
    def parse_not(self):
        if self.tok.kind == "NOT":
            t = self.take("NOT"); return Node("not", children=(self.parse_not(),), location=t.start)
        return self.parse_atom()
    def parse_atom(self):
        if self.tok.kind == "(":
            self.take("("); n = self.parse_or(); self.take(")"); return n
        if self.tok.kind in ("EVERY", "EXISTS"):
            q = self.tok; self.i += 1; self.take("(")
            collection = self.parse_path(); self.take(","); predicate = self.parse_or(); self.take(")")
            if self.contains_quantifier(predicate):
                raise SelectionExpressionError("QUANTIFIER_NESTED", q.start, "nested quantifiers prohibited")
            return Node(q.kind.lower(), collection.value, (predicate,), q.start)
        left = self.parse_value()
        if self.tok.kind == "OP":
            op = self.take("OP"); return Node("compare", op.value, (left, self.parse_value()), op.start)
        if self.tok.kind == "IN":
            op = self.take("IN"); target = self.parse_membership_target()
            if target.kind == "path" and target.value == "record_universe":
                raise SelectionExpressionError("INVALID_MEMBERSHIP_TARGET", target.location, "record-universe membership prohibited")
            return Node("membership", None, (left, target), op.start)
        return Node("truth", None, (left,), left.location)
    def parse_membership_target(self):
        nullable = self.tok.kind == "NULLABLE"
        if nullable:
            start = self.take("NULLABLE").start; self.take("{")
        elif self.tok.kind == "{": start = self.take("{").start
        else: return self.parse_path()
        values = []
        if self.tok.kind != "}":
            values.append(self.parse_literal())
            while self.tok.kind == ",":
                self.take(","); values.append(self.parse_literal())
        self.take("}")
        return Node("nullable_set" if nullable else "set", None, tuple(values), start)
    def parse_value(self): return self.parse_literal() if self.tok.kind == "LITERAL" else self.parse_path()
    def parse_literal(self):
        t = self.take("LITERAL"); return Node("literal", t.value, location=t.start)
    def parse_path(self):
        first = self.take("IDENT"); parts = [first.value]
        while self.tok.kind == ".":
            self.take("."); parts.append(self.take("IDENT").value)
        return Node("path", ".".join(parts), location=first.start)
    @staticmethod
    def contains_quantifier(n):
        return n.kind in ("every", "exists") or any(Parser.contains_quantifier(c) for c in n.children)

def parse(source: str) -> Node: return Parser(source).parse()

def _type(value):
    if value is None: return "null"
    if isinstance(value, bool): return "boolean"
    if isinstance(value, int): return "integer"
    if isinstance(value, str): return "string"
    return type(value).__name__

def _resolve(path, context, location):
    value = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise SelectionExpressionError("MISSING_FIELD", location, f"field path {path!r} is MISSING")
        value = value[part]
    return value

def _same_type(a, b, location):
    if a is not None and b is not None and _type(a) != _type(b):
        raise SelectionExpressionError("TYPE_MISMATCH", location, f"cannot compare {_type(a)} with {_type(b)}")

def _compare(op, a, b, location):
    if op in ("==", "!="):
        if a is None or b is None:
            eq = a is None and b is None
            return eq if op == "==" else not eq
        _same_type(a, b, location)
        if _type(a) not in ("boolean", "integer", "string"):
            raise SelectionExpressionError(
                "TYPE_MISMATCH", location, "equality requires scalar operands"
            )
        eq = a == b
        return eq if op == "==" else not eq
    if a is None or b is None:
        raise SelectionExpressionError("NULL_ORDERED_COMPARISON", location, "ordered comparison involving null")
    _same_type(a, b, location)
    if not isinstance(a, (int, str)) or isinstance(a, bool):
        raise SelectionExpressionError("TYPE_MISMATCH", location, "ordering requires integers or strings")
    return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]

def _value(n, context):
    if n.kind == "literal": return n.value
    if n.kind == "path": return _resolve(n.value, context, n.location)
    raise AssertionError(n.kind)

def evaluate(node: Node, snapshot: dict[str, Any]) -> bool:
    def ev(n, context, in_predicate=False):
        if n.kind in ("literal", "path"): return _value(n, context)
        if n.kind == "truth":
            v = ev(n.children[0], context, in_predicate)
            if not isinstance(v, bool):
                raise SelectionExpressionError("TYPE_MISMATCH", n.location, "Boolean expression requires Boolean value")
            return v
        if n.kind == "compare":
            first_error = None
            try: a = _value(n.children[0], context)
            except SelectionExpressionError as exc: first_error, a = exc, None
            try: b = _value(n.children[1], context)
            except SelectionExpressionError as exc:
                if first_error is None: first_error = exc
                b = None
            if first_error is not None: raise first_error
            return _compare(n.value, a, b, n.location)
        if n.kind == "membership":
            first_error = None
            try: candidate = _value(n.children[0], context)
            except SelectionExpressionError as exc: first_error, candidate = exc, None
            target = n.children[1]
            try:
                members_or_target = None if target.kind in ("set", "nullable_set") else _value(target, context)
            except SelectionExpressionError as exc:
                if first_error is None: first_error = exc
                members_or_target = None
            if first_error is not None: raise first_error
            if target.kind in ("set", "nullable_set"):
                members = [_value(x, context) for x in target.children]
                if not members: raise SelectionExpressionError("INVALID_SET_MEMBER", target.location, "literal set cannot be empty")
                declared = next((x for x in members if x is not None), None)
                if target.kind == "set" and any(x is None for x in members):
                    raise SelectionExpressionError("INVALID_SET_MEMBER", target.location, "null requires nullable set declaration")
                if target.kind == "nullable_set" and declared is None:
                    raise SelectionExpressionError("INVALID_SET_MEMBER", target.location, "nullable set needs non-null declared type")
                if any(x is not None and declared is not None and _type(x) != _type(declared) for x in members):
                    raise SelectionExpressionError("INVALID_SET_MEMBER", target.location, "literal set has mixed types")
                if len({(type(x).__name__, repr(x)) for x in members}) != len(members):
                    raise SelectionExpressionError("DUPLICATE_SET_MEMBER", target.location, "literal set has duplicates")
            else:
                members = members_or_target
                if not isinstance(members, (list, tuple)):
                    raise SelectionExpressionError("INVALID_MEMBERSHIP_TARGET", target.location, "target must be literal set or typed collection")
                if len({_type(x) for x in members if x is not None}) > 1:
                    raise SelectionExpressionError("TYPE_MISMATCH", target.location, "typed collection has mixed types")
            for item in members: _same_type(candidate, item, n.location)
            found = False
            for item in members:
                if _compare("==", candidate, item, n.location): found = True
            return found
        if n.kind == "not":
            v = ev(n.children[0], context, in_predicate)
            if not isinstance(v, bool): raise SelectionExpressionError("TYPE_MISMATCH", n.location, "not requires Boolean operand")
            return not v
        if n.kind in ("and", "or"):
            first_error = None
            try: left = ev(n.children[0], context, in_predicate)
            except SelectionExpressionError as exc: first_error, left = exc, None
            if first_error is None and not isinstance(left, bool):
                first_error = SelectionExpressionError("TYPE_MISMATCH", n.children[0].location, "Boolean operator requires Boolean left operand")
            try: right = ev(n.children[1], context, in_predicate)
            except SelectionExpressionError as exc:
                if first_error is None: first_error = exc
                right = None
            if first_error is None and not isinstance(right, bool):
                first_error = SelectionExpressionError("TYPE_MISMATCH", n.children[1].location, "Boolean operator requires Boolean right operand")
            if first_error is not None: raise first_error
            return left and right if n.kind == "and" else left or right
        if n.kind in ("every", "exists"):
            if in_predicate: raise SelectionExpressionError("QUANTIFIER_NESTED", n.location, "nested quantifier prohibited")
            records = _resolve(n.value, snapshot, n.location)
            if not isinstance(records, list):
                raise SelectionExpressionError("INVALID_COLLECTION", n.location, "quantifier requires record array")
            ordered = sorted(records, key=lambda x: x["id"].encode("utf-8") if isinstance(x, dict) and isinstance(x.get("id"), str) else b"\xff")
            values, first_error = [], None
            for record in ordered:
                if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                    if first_error is None: first_error = SelectionExpressionError("INVALID_COLLECTION", n.location, "quantifier records require string id")
                    continue
                try:
                    result = ev(n.children[0], record, True)
                    if not isinstance(result, bool):
                        raise SelectionExpressionError("TYPE_MISMATCH", n.children[0].location, "quantifier predicate must be Boolean")
                    values.append(result)
                except SelectionExpressionError as exc:
                    if first_error is None: first_error = exc
            if first_error is not None: raise first_error
            return all(values) if n.kind == "every" else any(values)
        raise AssertionError(n.kind)
    result = ev(node, snapshot)
    if not isinstance(result, bool):
        raise SelectionExpressionError("TYPE_MISMATCH", node.location, "selection expression must evaluate to Boolean")
    return result

def evaluate_expression(source: str, snapshot: dict[str, Any]) -> bool:
    return evaluate(parse(source), snapshot)
