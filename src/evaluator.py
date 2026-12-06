"""Answer extraction, safe post-hoc external calculator (Appendix B), and accuracy metrics."""

from __future__ import annotations

import ast
import operator
import re
from typing import Any

_ALLOWED_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_ALLOWED_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _normalize_number_str(raw: str) -> str:
    cleaned = raw.replace(",", "").replace("$", "").strip()
    try:
        val = float(cleaned)
    except ValueError:
        return cleaned
    if val.is_integer():
        return str(int(val))
    return f"{val:.6g}"


def extract_answer(text: str, task_type: str = "numeric") -> str | None:
    """Extract normalized final answer from LLM output."""
    if not text:
        return None

    anchor_match = re.search(
        r"(?:the answer is|answer\s*:)\s*([^\n]+)",
        text,
        flags=re.IGNORECASE,
    )
    segment = anchor_match.group(1).strip() if anchor_match else text.strip()

    if task_type == "numeric":
        nums = re.findall(r"-?\$?\d[\d,]*(?:\.\d+)?", segment)
        if not nums:
            return None
        return _normalize_number_str(nums[0] if anchor_match else nums[-1])

    if task_type == "multiple_choice":
        m = re.search(r"\(?([a-eA-E])\)?", segment)
        return m.group(1).lower() if m else None

    if task_type == "yes_no":
        m = re.search(r"\b(yes|no)\b", segment, flags=re.IGNORECASE)
        return m.group(1).lower() if m else None

    if task_type == "date":
        m = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", segment)
        return m.group(1) if m else None

    if task_type == "string":
        m = re.search(r"[\"']?([a-zA-Z]+)[\"']?", segment)
        return m.group(1).lower() if m else None

    raise ValueError(f"Unsupported task_type: {task_type}")


def _eval_ast_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_ast_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY_OPS:
        return _ALLOWED_UNARY_OPS[type(node.op)](_eval_ast_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BIN_OPS:
        left = _eval_ast_node(node.left)
        right = _eval_ast_node(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ZeroDivisionError("division by zero")
        return _ALLOWED_BIN_OPS[type(node.op)](left, right)
    raise ValueError("Disallowed AST node in arithmetic expression")


def safe_eval_arithmetic(expr: str) -> float | None:
    """Safely evaluate a basic arithmetic expression without raw eval()."""
    normalized = expr.replace("×", "*").replace("x", "*").replace("÷", "/").replace(",", "").strip()
    if not normalized or not re.fullmatch(r"[\d\.\+\-\*/\(\)\s]+", normalized):
        return None
    try:
        tree = ast.parse(normalized, mode="eval")
        return _eval_ast_node(tree)
    except (SyntaxError, ValueError, ZeroDivisionError):
        return None


def apply_external_calculator(cot_text: str) -> str:
    """Post-hoc external calculator (Wei et al., 2022 Appendix B): recompute equations in CoT."""
    eq_pattern = re.compile(r"(\d[\d,\.\s\+\-\*x×/÷\(\)]+\d)\s*=\s*(-?\$?\d[\d,]*(?:\.\d+)?)")
    updated = cot_text
    last_calc: str | None = None

    for match in eq_pattern.finditer(cot_text):
        lhs, rhs = match.group(1), match.group(2)
        val = safe_eval_arithmetic(lhs)
        if val is None:
            continue
        calc_str = _normalize_number_str(str(val))
        old_rhs_norm = _normalize_number_str(rhs)
        if calc_str != old_rhs_norm:
            updated = updated.replace(match.group(0), f"{lhs.strip()} = {calc_str}", 1)
        last_calc = calc_str

    if last_calc is not None:
        updated = re.sub(
            r"(the answer is\s*)(-?\$?\d[\d,]*(?:\.\d+)?)",
            rf"\g<1>{last_calc}",
            updated,
            flags=re.IGNORECASE,
        )
    return updated


def compute_accuracy(
    predictions: list[str | None],
    references: list[str],
    task_type: str = "numeric",
) -> dict[str, Any]:
    """Compute exact-match accuracy (%) after task-specific normalization."""
    if len(predictions) != len(references):
        raise ValueError("predictions and references must have the same length")
    total = len(references)
    correct = 0
    for pred, ref in zip(predictions, references):
        if pred is None:
            continue
        if task_type == "numeric":
            if _normalize_number_str(pred) == _normalize_number_str(ref):
                correct += 1
        else:
            if pred.strip().lower() == ref.strip().lower():
                correct += 1
    acc = (correct / total * 100.0) if total else 0.0
    return {"correct": correct, "total": total, "accuracy": round(acc, 2)}
