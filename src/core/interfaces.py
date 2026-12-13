from dataclasses import dataclass, field
from pathlib import Path
import json
import re
from typing import Protocol

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Sample:
    id: str
    question: str
    gold: str
    options: dict = field(default_factory=dict)
    length: int = 0
    pattern: str = ""


@dataclass(frozen=True)
class Prompt:
    question: str
    examples: list
    method: str

    def render(self):
        if self.method not in ("standard", "cot"):
            raise ValueError(self.method)
        blocks = []
        for ex in self.examples:
            steps = ex["cot"].strip() + " " if self.method == "cot" else ""
            blocks.append(f"Q: {ex['question']}\nA: {steps}The answer is {ex['answer']}.")
        return "\n\n".join([*blocks, f"Q: {self.question}\nA:"])


@dataclass(frozen=True)
class GenerationResult:
    raw: str
    input_tokens: int
    output_tokens: int
    truncated: bool
    seconds: float
    batch_size: int
    peak_mib: list


@dataclass(frozen=True)
class EvaluationResult:
    answer: str | None
    correct: bool
    status: str


class InferenceEngine(Protocol):
    def generate(self, prompts: list[str], max_tokens: int) -> list[GenerationResult]: ...


def examples(bench):
    return json.loads((ROOT / "prompts" / f"{bench}.json").read_text(encoding="utf-8"))


NEXT_QUESTION = re.compile(r"(?:^|\n)[ \t]*(?:Q|Question):", re.I)


def answer_field(raw):
    """Ignore generated next questions; accept a marked answer or a short standalone answer."""
    block = NEXT_QUESTION.split(raw, maxsplit=1)[0].strip()
    parts = re.split(r"(?:the (?:final )?answer is\b|(?:final )?answer\s*:|####)\s*", block, flags=re.I)
    if len(parts) > 1:
        block = parts[-1].strip()
    elif "\n" in block:
        return ""
    return block.split("\n")[0].strip().rstrip(".!").strip().strip('"\u201c\u201d').strip()


def normalize_question(q):
    return " ".join(q.split("Answer Choices:")[0].casefold().split())
