import random
import re
from collections import Counter
from src.core.interfaces import Sample, answer_field, examples
from .names import FIRST_NAMES, LAST_NAMES


def last_letters(words):
    return "".join(word[-1].lower() for word in words)


def coin_answer(flips):
    return "no" if sum(flips) % 2 else "yes"


def make_item(bench, size, rng):
    if bench == "last_letter":
        words = [rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)] + \
            rng.sample(FIRST_NAMES + LAST_NAMES, size-2)
        question = f'Take the last letters of the words in "{" ".join(words)}" and concatenate them.'
        return question, last_letters(words), "-".join(w[-1].lower() for w in words)
    if bench != "coin_flip":
        raise ValueError(bench)
    names = rng.sample(FIRST_NAMES, size)
    flips = [rng.randrange(2) for _ in names]
    actions = [f"{name} flips the coin." if flip else f"{name} does not flip the coin." for name,
               flip in zip(names, flips)]
    return " ".join(["A coin is heads up.", *actions, "Is the coin still heads up?"]), coin_answer(flips), "".join(map(str, flips))


def partitions(bench, n, seed, pilot_count):
    if not n or n % 6:
        raise ValueError("Use equal even-sized length strata")
    rng = random.Random(seed)
    seen = {e["question"] for e in examples(bench)}
    result = {"main": [], "pilot": [], "smoke": []}
    for phase, total in (("main", n), ("pilot", pilot_count), ("smoke", 2)):
        for j, size in enumerate((2, 3, 4)):
            count = total//3 + (j < total % 3)
            labels = Counter()
            for i in range(count):
                for attempt in range(10000):
                    q, gold, pattern = make_item(bench, size, rng)
                    if q not in seen and (bench != "coin_flip" or labels[gold] < (count+1)//2):
                        break
                else:
                    raise ValueError("Cannot construct requested partition")
                seen.add(q)
                labels[gold] += 1
                result[phase].append(Sample(f"{phase}-{size}-{i:03}", q,
                                     gold, length=size, pattern=pattern))
        rng.shuffle(result[phase])
    return result


def extract_letter(raw, sample):
    text = answer_field(raw).lower()
    return text if re.fullmatch(r"[a-z]{%d}" % sample.length, text) else None


def extract_coin(raw, sample):
    text = answer_field(raw).lower()
    return text if text in {"yes", "no"} else None
