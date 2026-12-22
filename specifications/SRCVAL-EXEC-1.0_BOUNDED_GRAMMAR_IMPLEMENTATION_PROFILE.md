# SRCVAL-EXEC-1.0 — Bounded Grammar Implementation Profile (Draft)

**Status:** Implementation profile for review; subordinate to the pre-adoption SRCVAL-1.0.5 draft. It does not adopt or freeze either instrument.

## 1. Scope and exclusions

The reference engine preserves SRCVAL-1.0.4 §§5.1–5.5: MISSING differs from null; comparisons are type-strict; strings compare by exact Unicode scalar sequence; integers are signed 64-bit; unary minus is part of an integer literal; strings use JSON escaping; precedence is fixed; quantifier predicates see only the bound item; quantifier evaluation is strict/exhaustive; collections iterate by ascending UTF-8 identifier order; and errors fail closed.

Excluded: arithmetic, floating point, indexing, aggregation, arbitrary function calls, dynamic lookup, external/environment/filesystem access, implicit coercion, nested quantifiers, and record-universe membership. No Python eval/exec is used.

## 2. Lexical rules

Offsets are zero-based Unicode-scalar offsets into the decoded expression. Whitespace outside strings is insignificant. Strings use JSON escaping and preserve decoded content only when every decoded character is a Unicode scalar value; unpaired UTF-16 surrogate escapes are rejected as PARSE_INVALID_ESCAPE. Valid surrogate pairs decode to their corresponding scalar value. Integers are 0, a nonzero digit followed by digits, or - followed by one of those forms; values must fit signed 64-bit. Identifiers match [A-Za-z_][A-Za-z0-9_]*; field paths are dot-separated identifiers. Case-sensitive keywords: and, or, not, in, every, exists, true, false, null, nullable. Operators: ==, !=, <, <=, >, >=. Punctuation: (, ), {, }, comma, dot.

## 3. Grammar (EBNF)

```ebnf
expression          = or_expr ;
or_expr             = and_expr, { "or", and_expr } ;
and_expr            = not_expr, { "and", not_expr } ;
not_expr            = "not", not_expr | atom ;
atom                = "(", expression, ")"
                    | quantifier
                    | value, comparison_operator, value
                    | value, "in", membership_target
                    | boolean_value ;
quantifier          = ( "every" | "exists" ), "(", field_path, ",", expression, ")" ;
comparison_operator = "==" | "!=" | "<" | "<=" | ">" | ">=" ;
membership_target   = field_path | literal_set ;
literal_set         = [ "nullable" ], "{", literal, { ",", literal }, "}" ;
boolean_value       = field_path | "true" | "false" ;
value               = field_path | literal ;
field_path          = identifier, { ".", identifier } ;
literal             = string | integer | "true" | "false" | "null" ;
```

not binds more tightly than and, which binds more tightly than or; equal-precedence binary operators associate left-to-right. Parentheses override precedence. A complete parse must consume EOF. A bare Boolean field path or Boolean literal may serve as a predicate; its resolved value must be an actual Boolean. Other bare values fail with TYPE_MISMATCH. Literal sets cannot be empty. Nested quantifiers are prohibited.

## 4. Operand and membership semantics

Field paths resolve against the immutable root snapshot; inside a quantifier predicate, the current record is the sole visible context. Missing path components raise MISSING_FIELD, never null or false.

A literal set has one non-null declared scalar type; null may appear only when the set is prefixed by nullable, e.g. nullable{1, null}. A nullable set must contain at least one non-null value. Duplicate members and mixed non-null types are rejected. A field-path membership target must resolve to a typed array; a bare string is not a collection. Mixed-type arrays fail. The exact bare target record_universe is rejected during parsing as INVALID_MEMBERSHIP_TARGET; its location is the first character of that target token.

Null equality follows SRCVAL-1.0.4 §5.1. Ordered comparisons involving null fail. Non-null comparisons require identical scalar types; ordering is supported only for integers and strings. No normalization or coercion occurs.

## 5. Evaluation and determinism

Evaluation is depth-first, left-to-right. and and or evaluate both operands even if the left operand decides the Boolean result. every and exists evaluate every record in ascending UTF-8 byte order of string id, even after a decisive result; the first error in that traversal is primary. every([]) is true; exists([]) is false. Missing or null quantifier collections are errors. Quantifier predicates and Boolean operators require actual Booleans. Nested quantifiers are prohibited.

## 6. Standardized errors and locations

Only the closed SRCVAL-EXEC-1.0 vocabulary is emitted: PARSE_INVALID_TOKEN, PARSE_INVALID_SYNTAX, PARSE_INVALID_ESCAPE, PARSE_TRAILING_TOKEN, MISSING_FIELD, TYPE_MISMATCH, NULL_ORDERED_COMPARISON, INVALID_COLLECTION, INVALID_MEMBERSHIP_TARGET, INVALID_SET_MEMBER, DUPLICATE_SET_MEMBER, INTEGER_OUT_OF_RANGE, QUANTIFIER_NESTED, and UNSUPPORTED_CONSTRUCT. No engine-specific category is introduced.

expression_location is the zero-based Unicode-scalar offset of the first character of the token where the error is detected; for a field path, it is the first character of that path. INVALID_MEMBERSHIP_TARGET points to the first character of the rejected target, not the in operator, preceding whitespace, or expression end. E13 therefore requires INVALID_MEMBERSHIP_TARGET@19. Standardized error output includes execution_contract_version, error_category, and expression_location.

## 7. Implementation and conformance status

The Python engine is one implementation. The repository now contains an owner-authorized, newly authored E01–E12 reconstruction suite at `tests/fixtures/at25/AT-25-E01-E12_owner_authorized_reconstruction.json`, plus the separately authored E13 controlled negative vector. The E01–E12 suite is explicitly **not** a recovered historical corpus: its expressions, snapshots, and expected outcomes were authored against this implementation profile because the historical executable corpus was not found in the inspected sources.

The project owner's instruction in the Project Loom conversation dated 2026-12-21 expressly authorized reconstruction of E01–E12 as new, owner-approved vectors. That authorization covers authorship of this replacement test suite only. It does not establish that the vectors reproduce the original scenario text, approve SRCVAL-1.0.5 adoption, assign a corrected grammar version, authorize publication/freeze, or establish historical Flint inventory syntax.

The regression suite executes all checks in E01–E12 against the Python reference engine. A separate JavaScript implementation is now present at `conformance/selection_expression_independent.mjs`. It uses a distinct lexer, parser, syntax representation, resolver, and evaluator and does not call the Python engine.

CI run #94 passed on commit `197d49ace30c1ac2099e0b6258ce846e9a0e41af`. The machine-comparable cross-check covered the 12 reconstructed vectors plus E13, 47 checks total. Boolean results, standardized error categories, and expression locations matched between the Python and JavaScript engines. E13 returned `INVALID_MEMBERSHIP_TARGET@19` in both implementations. The same CI run passed 115 Python unit tests, the separate E13 workflow check, persisted inquiry/plan validation, and the complete repository validator.

This constitutes implementation diversity, not independent third-party authorship: both engines and the harness were prepared in the same project work session. It does not establish external independent review or certification. The E01–E12 vectors remain newly authored, not historical. Neither the cross-engine pass nor the finite vector suite establishes historical AT-25 conformance, exhaustive grammar coverage, normative adoption, or G1-INV-01 operational reproducibility. This profile remains a review draft.
