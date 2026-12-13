from .interfaces import Prompt, examples, normalize_question


def build(bench, sample, method, shots):
    demos = examples(bench)
    if shots != len(demos):
        raise ValueError(f"Expected {shots} examples, found {len(demos)}")
    if normalize_question(sample.question) in {normalize_question(e["question"]) for e in demos}:
        raise ValueError("Evaluation question overlaps with a demonstration")
    return Prompt(sample.question, demos, method).render()
