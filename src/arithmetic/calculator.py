"""Post-hoc arithmetic on completed GSM8K CoT records (Wei et al., Appendix B)."""
import argparse
import ast
import csv
from fractions import Fraction
import json
from pathlib import Path
import re
from src.core.interfaces import NEXT_QUESTION


# A decimal point needs a digit on its right. A sentence-final period is punctuation.
LITERAL = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+"
TOKEN = re.compile(rf"(?:{LITERAL})|[()+*/−×÷-]|[xX]")
RHS = re.compile(rf"\s*\$?\s*([+−-]?(?:{LITERAL})(?:/[1-9]\d*)?)(?![\w/]|[,.]\d)")
# Reject an arithmetic continuation, without confusing x-prefixed words
# (e.g. xylophones) or parenthetical unit text with multiplication.
RHS_CONTINUATION = re.compile(
    r"[ \t]*(?:[-−%+*/×÷=^]|[xX](?:\b|(?=\d))|\([ \t]*[+−$.(\d-])")
# Scan backwards from '='. Keep unsupported tokens inside the candidate so parsing
# cannot silently evaluate only the suffix of e.g. '2 ** 3' or 'x^2 + 1'.
TAIL = re.compile(r"[\d.,$+\-−*/×÷xX()%^\t ]+$")
OPERATIONS = {ast.Add: lambda a, b: a+b, ast.Sub: lambda a, b: a-b,
              ast.Mult: lambda a, b: a*b, ast.Div: lambda a, b: a/b}


def number(text):
    return Fraction(text.replace(",", "").replace("−", "-"))


def compute(expression, values):
    """Evaluate a small numeric grammar using exact rational arithmetic."""
    if len(expression) > 256:
        raise ValueError("expression too long")
    expression = expression.strip().replace("−", "-")
    # A dollar sign is a prefix of a numeric operand, never a digit separator.
    for currency in re.finditer(r"\$", expression):
        before = expression[:currency.start()].rstrip()
        after = expression[currency.end():]
        if ((before and before[-1] not in "(+-*/×÷xX")
                or not re.match(rf"\s*[+-]?\s*(?:{LITERAL})", after)):
            raise ValueError("misplaced currency symbol")
    expression = expression.replace("$", "")
    # Reuse a previously printed fraction as one operand when it reappears
    # literally. Ordinary divisions retain their arithmetic precedence.
    prior_fractions = [re.escape(str(k)) for k in values if k.denominator != 1 and k > 0]
    fraction_pattern = "|".join(sorted(prior_fractions, key=len, reverse=True))
    token_pattern = TOKEN if not fraction_pattern else re.compile(
        rf"(?:{fraction_pattern})(?![\d.])|" + TOKEN.pattern)
    # A signed fraction is atomic only at an operand boundary. Do not consume
    # the binary minus in e.g. 3-1/2 when only -1/2 was previously reported.
    negatives = sorted((re.escape(str(k)) for k in values
                        if k.denominator != 1 and k < 0), key=len, reverse=True)
    negative_pattern = re.compile(rf"(?:{'|'.join(negatives)})(?![\d.])") if negatives else None
    tokens, pos = [], 0
    while pos < len(expression):
        if expression[pos].isspace():
            pos += 1
            continue
        expects_operand = not tokens or tokens[-1] in {"(", "+", "-", "*", "/", "×", "÷", "x", "X"}
        match = negative_pattern.match(expression, pos) if negative_pattern and expects_operand else None
        match = match or token_pattern.match(expression, pos)
        if not match:
            raise ValueError("unsupported expression")
        tokens.append(match.group())
        pos = match.end()
        if len(tokens) > 80:
            raise ValueError("unsupported expression")
    if not tokens:
        raise ValueError("unsupported expression")
    normalized = []
    literals = {}
    for token in tokens:
        if re.fullmatch(LITERAL, token) or token in {str(k) for k in values if k.denominator != 1}:
            name = f"v{len(literals)}"
            literals[name] = number(token)
            normalized.append(name)
        else:
            normalized.append({"x": "*", "X": "*", "×": "*", "÷": "/", "−": "-"}.get(token, token))
    tree = ast.parse(" ".join(normalized), mode="eval").body
    if not isinstance(tree, ast.BinOp):
        raise ValueError("no arithmetic operation")

    def value(key):
        if key in values and values[key] is None:
            raise ValueError("ambiguous repeated operand")
        return values.get(key, key)

    def visit(node):
        if isinstance(node, ast.Name):
            return value(literals[node.id])
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            sign = -1 if isinstance(node.op, ast.USub) else 1
            if isinstance(node.operand, ast.Name):
                return value(sign*literals[node.operand.id])
            return sign*visit(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
            result = OPERATIONS[type(node.op)](visit(node.left), visit(node.right))
            if max(result.numerator.bit_length(), result.denominator.bit_length()) > 512:
                raise ValueError("result too large")
            return result
        raise ValueError("unsupported syntax")
    return visit(tree)


def correct(raw, original):
    """Return a derived prediction and audit trail. This function never sees gold."""
    text = NEXT_QUESTION.split(raw, maxsplit=1)[0]
    values, trace = {}, []
    # previous_end prevents the RHS of an earlier equation from being read as
    # part of the next LHS; chained equality receives the conservative fallback.
    previous_end = 0
    for sep in re.finditer("=", text):
        prefix = text[previous_end:sep.start()]
        operator_tail = TAIL.search(prefix)
        rhs = RHS.match(text, sep.end())
        expr = (operator_tail.group().strip() if operator_tail else "")
        # Remove a sentence delimiter before the expression, but preserve .25.
        expr = re.sub(r"^[.,]\s+", "", expr)
        prior = prefix[:operator_tail.start()] if operator_tail else prefix
        glued = bool(prior and operator_tail and not operator_tail.group()[0].isspace()
                     and (prior[-1].isalnum() or prior[-1] in "_)]^%"))
        try:
            if not rhs or glued or RHS_CONTINUATION.match(text, rhs.end()):
                raise ValueError("non-numeric equation")
            reported = number(rhs[1])
            calculated = compute(expr, values)
        except (ValueError, ZeroDivisionError, SyntaxError, KeyError, RecursionError) as exc:
            trace.append(dict(expression=expr, reason=str(exc)))
            return original, "unsupported_or_ambiguous", trace
        trace.append(dict(expression=expr, reported=str(reported), calculated=str(calculated)))
        if reported in values and values[reported] != calculated:
            values[reported] = None
        else:
            values[reported] = calculated
        previous_end = rhs.end()
    if not trace:
        return original, "no_equation", trace
    if original is None:
        return original, "no_final_answer", trace
    key = number(original)
    if key not in values or values[key] is None:
        return original, "no_unique_final_match", trace
    answer = str(values[key])
    return answer, ("updated" if answer != original else "unchanged"), trace


def postprocess(rows):
    for r in rows:
        if (r["phase"], r["bench"], r["method"]) != ("main", "gsm8k", "cot"):
            continue
        answer, rule, trace = correct(r["raw"], r["answer"])
        yield dict(model=r["model"], id=r["id"], source_hash=r["configuration_hash"], gold=r["gold"],
                   cot_answer=r["answer"], calculator_answer=answer, cot_correct=r["correct"],
                   calculator_correct=answer == r["gold"], rule=rule, equations=trace)


def export(rows, folder, planned_models):
    from collections import defaultdict
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    grouped = defaultdict(list)
    with (folder/"predictions.jsonl").open("w", encoding="utf-8") as f:
        for row in postprocess(rows):
            grouped[row["model"]].append(row)
            f.write(json.dumps(row, ensure_ascii=False)+"\n")
    with (folder/"accuracy.csv").open("w", newline="", encoding="utf-8") as f:
        header = ["model", "planned", "evaluated", "complete", "correct_cot", "correct_calculator",
                  "pct_cot", "pct_calculator", "change_pp", "changed", "with_equations", "unsupported"]
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for model, planned in planned_models.items():
            data = grouped[model]
            n = len(data)
            before = sum(r["cot_correct"] for r in data)
            after = sum(r["calculator_correct"] for r in data)
            w.writerow(dict(model=model, planned=planned, evaluated=n, complete=n == planned,
                            correct_cot=before, correct_calculator=after, pct_cot=100*before/n if n else None,
                            pct_calculator=100*after/n if n else None, change_pp=100*(after-before)/n if n else None,
                            changed=sum(r["rule"] == "updated" for r in data), with_equations=sum(bool(r["equations"]) for r in data),
                            unsupported=sum(r["rule"] == "unsupported_or_ambiguous" for r in data)))


def main():
    parser = argparse.ArgumentParser(description="CPU post-processing for saved CK_HTTM GSM8K outputs.")
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    spec = manifest["settings"]["config"]["benchmarks"]["gsm8k"]
    if args.out.exists() and any(args.out.iterdir()):
        parser.error("Choose a new or empty calculator output directory")
    seen = set()

    def rows(f):
        for line in f:
            r = json.loads(line)
            if r["configuration_hash"] != manifest["hash"]:
                raise ValueError("Record does not match the selected manifest")
            key = tuple(r[k] for k in ("phase", "model", "bench", "method", "id"))
            if key in seen:
                raise ValueError("Duplicate prediction")
            seen.add(key)
            yield r
    with args.predictions.open(encoding="utf-8") as f:
        export(rows(f), args.out, {m: spec["n"] for m in spec["priorities"]})


if __name__ == "__main__":
    main()
