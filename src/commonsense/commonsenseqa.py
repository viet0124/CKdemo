import re
from src.core.interfaces import Sample, answer_field


def adapt(row, index):
    labels, texts = row["choices"]["label"], row["choices"]["text"]
    options = dict(zip(labels, texts, strict=True))
    if set(options) != set("ABCDE") or row["answerKey"] not in options:
        raise ValueError(f"Invalid labeled CSQA row: {row['id']}")
    choices = " ".join(f"({k.lower()}) {v}" for k, v in options.items())
    return Sample(row["id"], f"{row['question']} Answer Choices: {choices}", row["answerKey"], options)


def _norm(text):
    return " ".join(text.casefold().split())


def extract(raw, sample):
    text = answer_field(raw).casefold()
    match = re.fullmatch(r"(?:option\s+)?(?:\(([a-e])\)|([a-e])\)?)", text)
    if match:
        label = (match[1] or match[2]).upper()
        return label if label in sample.options else None
    combo = re.fullmatch(
        r"(?:option\s+)?(?:\(([a-e])\)|([a-e])\))\s*[:\u2013\u2014-]?\s*(.+)"
        r"|(?:option\s+)?([a-e])\s*[:\u2013\u2014-]\s*(.+)",
        text,
    )
    if combo:
        label = (combo[1] or combo[2] or combo[4]).upper()
        rest = combo[3] if combo[3] is not None else combo[5]
        if label in sample.options and _norm(rest) == _norm(sample.options[label]):
            return label
        return None
    norm_text = _norm(text)
    lookup = [k for k, v in sample.options.items() if _norm(v) == norm_text]
    return lookup[0] if len(lookup) == 1 else None
