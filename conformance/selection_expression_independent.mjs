// Independent JavaScript implementation of the bounded SRCVAL-EXEC-1.0 profile.
// Deliberately separate from the Python parser: code-point scanner, Pratt-style
// recursive descent, immutable syntax nodes, and a distinct evaluation path.
const MIN = -(1n << 63n);
const MAX = (1n << 63n) - 1n;
const KEYWORDS = new Set(["and", "or", "not", "in", "every", "exists", "nullable"]);

export class ExpressionFault extends Error {
  constructor(category, location, detail) {
    super(detail);
    this.category = category;
    this.location = location;
  }
}

const fault = (category, location, detail) => { throw new ExpressionFault(category, location, detail); };
const scalarType = (v) => {
  if (v === null) return "null";
  if (typeof v === "boolean") return "boolean";
  if (typeof v === "string") return "string";
  if (typeof v === "bigint" || (typeof v === "number" && Number.isSafeInteger(v))) return "integer";
  return Array.isArray(v) ? "array" : typeof v === "object" ? "object" : "unsupported";
};
const asInteger = (v, at) => {
  if (typeof v === "bigint") return v;
  if (typeof v === "number" && Number.isSafeInteger(v)) return BigInt(v);
  fault("TYPE_MISMATCH", at, "integer value is not exactly representable");
};
const sameType = (a, b, at) => {
  if (a !== null && b !== null && scalarType(a) !== scalarType(b)) {
    fault("TYPE_MISMATCH", at, "operand types differ");
  }
};
const cmp = (op, a, b, at) => {
  if (op === "==" || op === "!=") {
    let equal;
    if (a === null || b === null) equal = a === null && b === null;
    else {
      sameType(a, b, at);
      const t = scalarType(a);
      if (!["boolean", "integer", "string"].includes(t)) fault("TYPE_MISMATCH", at, "equality requires scalar operands");
      equal = t === "integer" ? asInteger(a, at) === asInteger(b, at) : a === b;
    }
    return op === "==" ? equal : !equal;
  }
  if (a === null || b === null) fault("NULL_ORDERED_COMPARISON", at, "ordered comparison involving null");
  sameType(a, b, at);
  const t = scalarType(a);
  if (t !== "integer" && t !== "string") fault("TYPE_MISMATCH", at, "ordering requires integers or strings");
  const x = t === "integer" ? asInteger(a, at) : a;
  const y = t === "integer" ? asInteger(b, at) : b;
  if (op === "<") return x < y;
  if (op === "<=") return x <= y;
  if (op === ">") return x > y;
  return x >= y;
};

function lex(source) {
  const chars = Array.from(source);
  const out = [];
  let p = 0;
  const push = (kind, value, start) => out.push({kind, value, start});
  while (p < chars.length) {
    const ch = chars[p];
    if (/\s/u.test(ch)) { p++; continue; }
    const start = p;
    if (ch === '"') {
      let q = p + 1, escaped = false, closed = false;
      while (q < chars.length) {
        const c = chars[q];
        if (c === "\\") {
          const slash = q;
          const next = chars[q + 1];
          if (next === undefined) fault("PARSE_INVALID_ESCAPE", slash, "incomplete JSON escape");
          if ('"\\/bfnrt'.includes(next)) { q += 2; continue; }
          if (next === "u") {
            const digits = chars.slice(q + 2, q + 6);
            if (digits.length !== 4 || digits.some(d => !/[0-9A-Fa-f]/.test(d))) {
              fault("PARSE_INVALID_ESCAPE", slash, "invalid Unicode escape");
            }
            q += 6; continue;
          }
          fault("PARSE_INVALID_ESCAPE", slash, "invalid JSON escape");
        }
        if (c === '"') { q++; closed = true; break; }
        if (c.codePointAt(0) < 0x20) fault("PARSE_INVALID_ESCAPE", q, "unescaped control character");
        q++;
      }
      if (!closed) fault("PARSE_INVALID_ESCAPE", chars.length, "unterminated JSON string");
      const raw = chars.slice(p, q).join("");
      let value;
      try { value = JSON.parse(raw); }
      catch { fault("PARSE_INVALID_ESCAPE", start, "invalid JSON string escape"); }
      if (typeof value !== "string") fault("PARSE_INVALID_SYNTAX", start, "string expected");
      if (Array.from(value).some(c => {
        const n = c.codePointAt(0);
        return n >= 0xD800 && n <= 0xDFFF;
      })) fault("PARSE_INVALID_ESCAPE", start, "unpaired surrogate");
      push("LIT", value, start); p = q; continue;
    }
    if ("(),{}.".includes(ch)) { push(ch, ch, start); p++; continue; }
    const two = chars.slice(p, p + 2).join("");
    if (["==", "!=", "<=", ">="].includes(two)) { push("CMP", two, start); p += 2; continue; }
    if (ch === "<" || ch === ">") { push("CMP", ch, start); p++; continue; }
    if (ch === "-" || /[0-9]/.test(ch)) {
      let q = p;
      if (chars[q] === "-") q++;
      if (q >= chars.length || !/[0-9]/.test(chars[q])) fault("PARSE_INVALID_TOKEN", start, "minus must begin an integer literal");
      if (chars[q] === "0") q++;
      else { while (q < chars.length && /[0-9]/.test(chars[q])) q++; }
      const raw = chars.slice(p, q).join("");
      let value;
      try { value = BigInt(raw); } catch { fault("INTEGER_OUT_OF_RANGE", start, "invalid integer"); }
      if (value < MIN || value > MAX) fault("INTEGER_OUT_OF_RANGE", start, "integer outside signed 64-bit range");
      push("LIT", value, start); p = q; continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let q = p + 1;
      while (q < chars.length && /[A-Za-z0-9_]/.test(chars[q])) q++;
      const word = chars.slice(p, q).join("");
      if (word === "true") push("LIT", true, start);
      else if (word === "false") push("LIT", false, start);
      else if (word === "null") push("LIT", null, start);
      else if (KEYWORDS.has(word)) push(word.toUpperCase(), word, start);
      else push("IDENT", word, start);
      p = q; continue;
    }
    fault("PARSE_INVALID_TOKEN", start, "unrecognized character");
  }
  out.push({kind:"EOF", value:null, start:chars.length});
  return out;
}

class Reader {
  constructor(source) { this.tokens = lex(source); this.i = 0; }
  get t() { return this.tokens[this.i]; }
  take(kind) {
    if (this.t.kind !== kind) fault("PARSE_INVALID_SYNTAX", this.t.start, "unexpected token");
    return this.tokens[this.i++];
  }
  parse() {
    const tree = this.orExpr();
    if (this.t.kind !== "EOF") fault("PARSE_TRAILING_TOKEN", this.t.start, "input remains after expression");
    return tree;
  }
  orExpr() {
    let n = this.andExpr();
    while (this.t.kind === "OR") { const at=this.take("OR").start; n={k:"or",a:at,c:[n,this.andExpr()]}; }
    return n;
  }
  andExpr() {
    let n = this.notExpr();
    while (this.t.kind === "AND") { const at=this.take("AND").start; n={k:"and",a:at,c:[n,this.notExpr()]}; }
    return n;
  }
  notExpr() {
    if (this.t.kind === "NOT") { const at=this.take("NOT").start; return {k:"not",a:at,c:[this.notExpr()]}; }
    return this.atom();
  }
  atom() {
    if (this.t.kind === "(") { this.take("("); const n=this.orExpr(); this.take(")"); return n; }
    if (this.t.kind === "EVERY" || this.t.kind === "EXISTS") {
      const q=this.t; this.i++; this.take("("); const path=this.path(); this.take(","); const pred=this.orExpr(); this.take(")");
      if (hasQuantifier(pred)) fault("QUANTIFIER_NESTED", q.start, "nested quantifier is prohibited");
      return {k:q.kind.toLowerCase(),a:q.start,v:path.v,c:[pred]};
    }
    const left=this.value();
    if (this.t.kind === "CMP") { const op=this.take("CMP"); return {k:"cmp",a:op.start,v:op.value,c:[left,this.value()]}; }
    if (this.t.kind === "IN") {
      const op=this.take("IN"); const target=this.membershipTarget();
      if (target.k==="path" && target.v.length===1 && target.v[0]==="record_universe") fault("INVALID_MEMBERSHIP_TARGET",target.a,"record_universe is not a supported target");
      return {k:"in",a:op.start,c:[left,target]};
    }
    return {k:"truth",a:left.a,c:[left]};
  }
  membershipTarget() {
    let nullable=false, at=this.t.start;
    if (this.t.kind==="NULLABLE") { nullable=true; at=this.take("NULLABLE").start; this.take("{"); }
    else if (this.t.kind==="{") { at=this.take("{").start; }
    else return this.path();
    const members=[];
    if (this.t.kind!=="}") { members.push(this.literal()); while(this.t.kind===","){this.take(",");members.push(this.literal());} }
    this.take("}");
    return {k:nullable?"nullableSet":"set",a:at,c:members};
  }
  value() { return this.t.kind==="LIT" ? this.literal() : this.path(); }
  literal() { const t=this.take("LIT"); return {k:"lit",v:t.value,a:t.start}; }
  path() {
    const first=this.take("IDENT"), parts=[first.value];
    while(this.t.kind==="."){this.take(".");parts.push(this.take("IDENT").value);}
    return {k:"path",v:parts,a:first.start};
  }
}
const hasQuantifier = n => n.k==="every" || n.k==="exists" || (n.c||[]).some(hasQuantifier);
const parse = source => new Reader(source).parse();

function resolve(path, context, at) {
  let v=context;
  for (const key of path) {
    if (v===null || typeof v!=="object" || Array.isArray(v) || !Object.hasOwn(v,key)) {
      fault("MISSING_FIELD",at,"field path is missing");
    }
    v=v[key];
  }
  return v;
}
function utf8Compare(a,b) {
  const x=new TextEncoder().encode(a), y=new TextEncoder().encode(b);
  for(let i=0;i<Math.min(x.length,y.length);i++) if(x[i]!==y[i]) return x[i]-y[i];
  return x.length-y.length;
}
function readValue(n, context) { return n.k==="lit" ? n.v : resolve(n.v,context,n.a); }

function run(tree, root) {
  function visit(n, context) {
    if(n.k==="lit" || n.k==="path") return readValue(n,context);
    if(n.k==="truth") {
      const v=visit(n.c[0],context);
      if(typeof v!=="boolean") fault("TYPE_MISMATCH",n.a,"predicate is not Boolean");
      return v;
    }
    if(n.k==="cmp") {
      let left, right, first;
      try{left=readValue(n.c[0],context);}catch(e){if(e instanceof ExpressionFault)first=e;else throw e;}
      try{right=readValue(n.c[1],context);}catch(e){if(e instanceof ExpressionFault && !first)first=e;else if(!(e instanceof ExpressionFault))throw e;}
      if(first)throw first;
      return cmp(n.v,left,right,n.a);
    }
    if(n.k==="in") {
      let candidate, targetValue, first;
      try{candidate=readValue(n.c[0],context);}catch(e){if(e instanceof ExpressionFault)first=e;else throw e;}
      const target=n.c[1];
      if(target.k==="path") {
        try{targetValue=readValue(target,context);}catch(e){if(e instanceof ExpressionFault && !first)first=e;else if(!(e instanceof ExpressionFault))throw e;}
      }
      if(first)throw first;
      let values;
      if(target.k==="set" || target.k==="nullableSet") {
        values=target.c.map(x=>x.v);
        const declared=values.find(x=>x!==null);
        if(values.length===0)fault("INVALID_SET_MEMBER",target.a,"empty literal set");
        if(target.k==="set" && values.some(x=>x===null))fault("INVALID_SET_MEMBER",target.a,"null requires nullable set");
        if(target.k==="nullableSet" && declared===undefined)fault("INVALID_SET_MEMBER",target.a,"nullable set needs a non-null member");
        if(values.some(x=>x!==null && declared!==undefined && scalarType(x)!==scalarType(declared)))fault("INVALID_SET_MEMBER",target.a,"mixed literal set types");
        const keys=values.map(x=>x===null?"null":scalarType(x)+":"+String(x));
        if(new Set(keys).size!==keys.length)fault("DUPLICATE_SET_MEMBER",target.a,"duplicate literal set member");
      } else {
        values=targetValue;
        if(!Array.isArray(values))fault("INVALID_MEMBERSHIP_TARGET",target.a,"membership target is not an array");
        const kinds=new Set(values.filter(x=>x!==null).map(scalarType));
        if(kinds.size>1)fault("TYPE_MISMATCH",target.a,"typed array contains mixed types");
      }
      for(const item of values) sameType(candidate,item,n.a);
      let matched=false;
      for(const item of values) if(cmp("==",candidate,item,n.a)) matched=true;
      return matched;
    }
    if(n.k==="not") {
      const v=visit(n.c[0],context);
      if(typeof v!=="boolean")fault("TYPE_MISMATCH",n.a,"not operand is not Boolean");
      return !v;
    }
    if(n.k==="and" || n.k==="or") {
      let l,r,first;
      try{l=visit(n.c[0],context);}catch(e){if(e instanceof ExpressionFault)first=e;else throw e;}
      if(!first && typeof l!=="boolean")first=new ExpressionFault("TYPE_MISMATCH",n.c[0].a,"left operand is not Boolean");
      try{r=visit(n.c[1],context);}catch(e){if(e instanceof ExpressionFault && !first)first=e;else if(!(e instanceof ExpressionFault))throw e;}
      if(!first && typeof r!=="boolean")first=new ExpressionFault("TYPE_MISMATCH",n.c[1].a,"right operand is not Boolean");
      if(first)throw first;
      return n.k==="and" ? l&&r : l||r;
    }
    if(n.k==="every" || n.k==="exists") {
      const records=resolve(n.v,root,n.a);
      if(!Array.isArray(records))fault("INVALID_COLLECTION",n.a,"quantifier target is not an array");
      const ordered=[...records].sort((a,b)=>{
        const av=!!(a && typeof a.id==="string"), bv=!!(b && typeof b.id==="string");
        if(av!==bv) return av ? -1 : 1;
        return av ? utf8Compare(a.id,b.id) : 0;
      });
      const results=[]; let first;
      for(const record of ordered) {
        if(!record || typeof record!=="object" || Array.isArray(record) || typeof record.id!=="string") {
          if(!first)first=new ExpressionFault("INVALID_COLLECTION",n.a,"record lacks string id");
          continue;
        }
        try {
          const result=visit(n.c[0],record);
          if(typeof result!=="boolean")fault("TYPE_MISMATCH",n.c[0].a,"quantifier predicate is not Boolean");
          results.push(result);
        } catch(e) { if(e instanceof ExpressionFault){if(!first)first=e;} else throw e; }
      }
      if(first)throw first;
      return n.k==="every" ? results.every(Boolean) : results.some(Boolean);
    }
    fault("UNSUPPORTED_CONSTRUCT",n.a,"unknown syntax node");
  }
  const result=visit(tree,root);
  if(typeof result!=="boolean")fault("TYPE_MISMATCH",tree.a,"whole expression is not Boolean");
  return result;
}
export function evaluateExpression(source,snapshot) {
  return run(parse(source),snapshot);
}
