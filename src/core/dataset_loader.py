import random
from .interfaces import examples, normalize_question


def partition(bench, rows, adapt, n, seed, pilot_count):
    blocked = {normalize_question(e["question"]) for e in examples(bench)}
    pool = []
    ids = set()
    for index, row in enumerate(rows):
        item = adapt(row, index)
        key = normalize_question(item.question)
        if key in blocked:
            continue
        if item.id in ids:
            raise ValueError(f"Repeated sample ID: {item.id}")
        ids.add(item.id)
        blocked.add(key)
        pool.append(item)
    random.Random(seed).shuffle(pool)
    if len(pool) < n + pilot_count + 2:
        raise ValueError("Insufficient unique samples")
    return dict(main=pool[:n], pilot=pool[n:n+pilot_count], smoke=pool[n+pilot_count:n+pilot_count+2])


def load(bench, spec, seed, pilot_count):
    if bench in ("last_letter", "coin_flip"):
        from src.symbolic.tasks import partitions
        return partitions(bench, spec["n"], seed, pilot_count)
    from datasets import load_dataset
    if bench == "gsm8k":
        from src.arithmetic.gsm8k import adapt
    elif bench == "commonsenseqa":
        from src.commonsense.commonsenseqa import adapt
    else:
        raise ValueError(bench)
    rows = load_dataset(spec["dataset"], spec["subset"], split=spec["split"], revision=spec["revision"])
    return partition(bench, rows, adapt, spec["n"], seed, pilot_count)
