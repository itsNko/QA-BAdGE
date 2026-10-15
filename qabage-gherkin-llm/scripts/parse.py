"""
parse.py — read .feature files into one internal structure, and run gherkin-lint.

Parsing strategy
  * The official Cucumber parser (gherkin-official) decides validity. When it
    accepts a file, its AST is the source of every structure used later.
  * When it rejects a file, a tolerant line-based parser still extracts the
    scenarios so the QABAGE attributes can be assessed; the file is marked invalid.
  * Linting uses the real gherkin-lint (pinned rules in env/gherkin-lint.json).

Internal structure
  doc  = {title, description, tags, background: [step] , scenarios: [scenario], comments: [{line, text}]}
  scenario = {sid, kind, title, line, end_line, steps: [step], examples: [{headers, rows}], comments}
  step = {kw, stage, text, argument, line, norm_lit, norm_abs}
     kw     : the keyword as written (Given/When/Then/And/But/*)
     stage  : Given/When/Then — And/But/* inherit the stage of the previous step
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

# A single-quoted value must open and close at a word boundary, so apostrophes
# ("Bill's car and Anna's bike") are not read as a quoted value.
QUOTE_RE = re.compile(r'"[^"]*"|(?<![\w])\'[^\']*\'(?![\w])')
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\b")
PLACEHOLDER_RE = re.compile(r"<[^>]+>")
LITERAL_RE = re.compile(QUOTE_RE.pattern + r"|<[^>]+>|\b\d+(?:[.,]\d+)?\b")
KEYWORD_STAGE = {"Given": "Given", "When": "When", "Then": "Then"}
PARSE_MASK = "LITERAL"   # stands in for a masked value in text sent to the linguistic parser


def literal_values(text):
    """Literal values of a step in order of appearance (quotes stripped, lower case)."""
    return [m.group(0).strip("\"'<>").strip().lower() for m in LITERAL_RE.finditer(text)]


def mask_display(text):
    """Text shown to the judge when literals are excluded: values become ⟨value⟩ / ⟨n⟩."""
    t = QUOTE_RE.sub("⟨value⟩", text)
    t = PLACEHOLDER_RE.sub("⟨value⟩", t)
    return NUMBER_RE.sub("⟨n⟩", t)


def parse_text(text, literals):
    """Text given to the linguistic parser. Excluded literals become one neutral token that
    nlp.py drops; numbers stay, because a numeral marks an indefinite mention ("10 XEM").
    Included literals keep their words, without the quote marks or angle brackets."""
    if literals == "exclude":
        t = QUOTE_RE.sub(PARSE_MASK, text)
        return PLACEHOLDER_RE.sub(PARSE_MASK, t)
    t = QUOTE_RE.sub(lambda m: m.group(0)[1:-1], text)
    return PLACEHOLDER_RE.sub(lambda m: m.group(0)[1:-1], t)


def norm_lit(text):
    """Lower-cased, whitespace-collapsed text. Used for exact comparisons."""
    return re.sub(r"\s+", " ", text).strip().lower()


def norm_abs(text):
    """Like norm_lit, but literal values (quotes, numbers, <placeholders>) are abstracted."""
    t = QUOTE_RE.sub('"{v}"', text)
    t = PLACEHOLDER_RE.sub("<p>", t)
    t = NUMBER_RE.sub("{n}", t)
    return norm_lit(t)


def make_step(kw, text, line, argument=None):
    return {"kw": kw, "stage": None, "text": text.strip(), "argument": argument, "line": line,
            "norm_lit": norm_lit(text), "norm_abs": norm_abs(text)}


def resolve_stages(steps):
    previous = None
    for step in steps:
        step["stage"] = KEYWORD_STAGE.get(step["kw"], previous or "Given")
        previous = step["stage"]
    return steps


def empty_doc():
    return {"title": None, "description": "", "tags": [], "background": [], "scenarios": [], "comments": []}


# ---------------------------------------------------------------------------
# Official parser
# ---------------------------------------------------------------------------
KEYWORD_TYPE = {"Context": "Given", "Action": "When", "Outcome": "Then", "Conjunction": "And"}


def official_parse(text):
    """Return (ok, errors, doc | None)."""
    from gherkin.parser import Parser
    try:
        ast = Parser().parse(text)
    except Exception as exc:  # CompositeParserException or a single ParserException
        errors = []
        for sub in getattr(exc, "errors", None) or [exc]:
            location = getattr(sub, "location", None) or {}
            errors.append({"line": location.get("line"), "message": str(sub)})
        return False, errors, None
    return True, [], _doc_from_ast(ast)


def _argument(ast_step):
    """A step's data table or doc string, rendered as text (the judge must see it)."""
    if ast_step.get("dataTable"):
        rows = ast_step["dataTable"]["rows"]
        return "\n".join("| " + " | ".join(c["value"] for c in r["cells"]) + " |" for r in rows)
    if ast_step.get("docString"):
        return ast_step["docString"]["content"]
    return None


def _steps_from_ast(ast_steps):
    steps = []
    for st in ast_steps:
        kw = st["keyword"].strip()
        if kw not in ("Given", "When", "Then", "And", "But", "*"):
            kw = KEYWORD_TYPE.get(st.get("keywordType"), "*")  # localized keywords
        steps.append(make_step(kw, st["text"], st["location"]["line"], _argument(st)))
    return resolve_stages(steps)


def _doc_from_ast(ast):
    doc = empty_doc()
    doc["comments"] = [{"line": c["location"]["line"], "text": c["text"].strip()} for c in ast.get("comments", [])]
    feature = ast.get("feature")
    if not feature:
        return doc
    doc["title"] = feature.get("name") or None
    doc["description"] = (feature.get("description") or "").strip()
    doc["tags"] = [t["name"] for t in feature.get("tags", [])]

    def collect(children, background):
        for child in children:
            if "background" in child:
                continue
            if "rule" in child:
                rule_bg = list(background)
                for rc in child["rule"].get("children", []):
                    if "background" in rc:
                        rule_bg += _steps_from_ast(rc["background"]["steps"])
                collect(child["rule"].get("children", []), rule_bg)
            elif "scenario" in child:
                sc = child["scenario"]
                examples = [{"headers": [c["value"] for c in (ex.get("tableHeader") or {}).get("cells", [])],
                             "rows": [[c["value"] for c in r["cells"]] for r in ex.get("tableBody", [])]}
                            for ex in sc.get("examples", [])]
                is_outline = bool(examples) or "outline" in sc["keyword"].lower() or "template" in sc["keyword"].lower()
                doc["scenarios"].append({
                    "kind": "Scenario Outline" if is_outline else "Scenario",
                    "title": sc.get("name") or "", "line": sc["location"]["line"],
                    "steps": _steps_from_ast(sc.get("steps", [])), "background": list(background),
                    "examples": examples, "comments": []})

    for child in feature.get("children", []):
        if "background" in child:
            doc["background"] = _steps_from_ast(child["background"]["steps"])
    collect(feature.get("children", []), doc["background"])
    return doc


# ---------------------------------------------------------------------------
# Tolerant parser (only when the official parser rejects the file)
# ---------------------------------------------------------------------------
HEADER_RE = re.compile(r"^(Feature|Rule|Background|Scenario Outline|Scenario Template|Scenario|Example|Examples|Scenarios):\s*(.*)$")
STEP_RE = re.compile(r"^(Given|When|Then|And|But|\*)(\s+(.*))?$")


def tolerant_parse(text):
    doc = empty_doc()
    current, in_docstring, delimiter, in_examples = None, False, None, False
    for n, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if in_docstring:
            in_docstring = s != delimiter
            continue
        if not s or s.startswith("@"):
            continue
        if s.startswith("#"):
            if not s.lower().startswith("# language:"):
                doc["comments"].append({"line": n, "text": s})
            continue
        if s.startswith('"""') or s.startswith("```"):
            in_docstring, delimiter = True, s[:3]
            continue
        header = HEADER_RE.match(s)
        if header:
            key, title = header.group(1), header.group(2).strip()
            in_examples = False
            if key == "Feature":
                doc["title"] = title or None
            elif key == "Background":
                current = {"background_marker": True, "steps": doc["background"]}
            elif key in ("Examples", "Scenarios") and current and "kind" in current:
                current["kind"] = "Scenario Outline"
                current["examples"].append({"headers": [], "rows": []})
                in_examples = True
            elif key != "Rule":
                current = {"kind": "Scenario Outline" if "Outline" in key or "Template" in key else "Scenario",
                           "title": title, "line": n, "steps": [], "background": doc["background"],
                           "examples": [], "comments": []}
                doc["scenarios"].append(current)
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if in_examples and current["examples"]:
                table = current["examples"][-1]
                if table["headers"]:
                    table["rows"].append(cells)
                else:
                    table["headers"] = cells
            continue
        step = STEP_RE.match(s)
        if step and current is not None:
            current["steps"].append(make_step(step.group(1), step.group(3) or "", n))
    resolve_stages(doc["background"])
    for sc in doc["scenarios"]:
        resolve_stages(sc["steps"])
        sc["background"] = list(doc["background"])
    return doc


# ---------------------------------------------------------------------------
def parse_file(path):
    """Parse one file. Returns {valid, errors, doc, n_lines}; scenarios get ids SC01..."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    ok, errors, doc = official_parse(text)
    if not ok:
        doc = tolerant_parse(text)
    n_lines = len(text.splitlines())
    starts = sorted(sc["line"] for sc in doc["scenarios"])
    for i, sc in enumerate(doc["scenarios"], start=1):
        sc["sid"] = f"SC{i:02d}"
        later = [s for s in starts if s > sc["line"]]
        sc["end_line"] = later[0] - 1 if later else n_lines
        sc["comments"] = [c for c in doc["comments"] if sc["line"] < c["line"] <= sc["end_line"]]
    return {"valid": ok, "errors": errors, "doc": doc, "n_lines": n_lines}


def run_gherkin_lint(env_home, lint_config, paths):
    """Return {absolute path: [{line, rule, message}]}. Stops if the linter can't run."""
    node = shutil.which("node")
    main_js = Path(env_home) / "node" / "node_modules" / "gherkin-lint" / "dist" / "main.js"
    if not node or not main_js.exists():
        raise SystemExit("gherkin-lint is not available. Run: python3 scripts/env.py check (then setup). "
                         "Do not work around this.")
    results = {str(Path(p).resolve()): [] for p in paths}
    files = list(results)
    for i in range(0, len(files), 200):
        proc = subprocess.run([node, str(main_js), "-c", str(lint_config), "-f", "json", *files[i:i + 200]],
                              capture_output=True, text=True)
        payload = proc.stdout.strip() or proc.stderr.strip()
        if not payload:
            continue
        try:
            entries = json.loads(payload[payload.find("["):])
        except ValueError:
            raise SystemExit("gherkin-lint returned unreadable output:\n" + payload[:2000])
        for entry in entries:
            results[str(Path(entry["filePath"]).resolve())] = [
                {"line": int(e["line"]) if str(e.get("line", "")).isdigit() else None,
                 "rule": e.get("rule"), "message": e.get("message")} for e in entry.get("errors", [])]
    return results
