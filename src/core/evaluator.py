from .interfaces import EvaluationResult


def evaluate(bench, sample, generation):
    if bench == "gsm8k":
        from src.arithmetic.gsm8k import extract
    elif bench == "commonsenseqa":
        from src.commonsense.commonsenseqa import extract
    elif bench == "last_letter":
        from src.symbolic.tasks import extract_letter as extract
    elif bench == "coin_flip":
        from src.symbolic.tasks import extract_coin as extract
    else:
        raise ValueError(bench)
    answer = extract(generation.raw, sample)
    if answer is None:
        status = "empty" if not generation.raw.strip() else (
            "truncated_invalid" if generation.truncated else "invalid")
    else:
        status = "correct" if answer == sample.gold else "wrong"
    return EvaluationResult(answer, answer == sample.gold, status)
