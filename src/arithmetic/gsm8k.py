import re
from fractions import Fraction
from src.core.interfaces import Sample, answer_field

NUMBER = r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:/[1-9]\d*)?"
UNITS = r"(?:dollars?|cents?|hours?|minutes?|seconds?|days?|weeks?|months?|years?|miles?|feet|meters?|kg|km|apples?|books?|tickets?|people|%)"


def extract(raw, sample=None):
    text = answer_field(raw).replace("−", "-")
    m = re.fullmatch(r"\$?\s*(" + NUMBER + r")\s*(?:" + UNITS + r")?", text, re.I)
    if not m:
        return None
    try:
        return str(Fraction(m[1].replace(",", "")))
    except (ValueError, ZeroDivisionError):
        return None


def adapt(row, index):
    head, sep, gold = row["answer"].rpartition("####")
    value = extract(gold)
    if not sep or value is None:
        raise ValueError(f"Invalid GSM8K label at {index}")
    return Sample(str(index), row["question"], value)
