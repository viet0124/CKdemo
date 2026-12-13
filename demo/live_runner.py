"""Live Q&A runner using the EXACT Qwen2.5 Base models & prompts from the research repo.

- Does NOT modify any file in `src/`.
- Uses pinned revisions from `configs/base.yaml`, exact `Prompt(...).render()` and `examples()`,
  exact `NEXT_QUESTION` stop boundary, and exact benchmark `extract()` functions.
- Auto-selects CUDA GPU (float16 / 4-bit NF4 if bitsandbytes available) or falls back to CPU
  (recommended `0.5B` or `1.5B` on CPU) so the teacher can test a brand-new question during Q&A.
"""

from __future__ import annotations

import time
from typing import Any

from src.core.evaluator import evaluate as repo_evaluate
from src.core.inference import trim_block
from src.core.interfaces import GenerationResult, NEXT_QUESTION, Prompt, Sample, examples

SUPPORTED_LIVE_BENCHES = ("gsm8k", "commonsenseqa", "coin_flip", "last_letter")


def build_live_prompts(bench: str, question: str) -> dict[str, str]:
    """Render exact Standard & CoT prompts using the repo's official exemplars."""
    demos = examples(bench)
    return {
        "standard": Prompt(question.strip(), demos, "standard").render(),
        "cot": Prompt(question.strip(), demos, "cot").render(),
    }


def _infer_last_letter_length(question: str, raw: str) -> int:
    import re
    from src.core.interfaces import answer_field
    m = re.search(r'["\u201c]([^"\u201d]+)["\u201d]', question)
    if m:
        return max(1, len(m.group(1).split()))
    ans = answer_field(raw).strip()
    return len(ans) if ans.isalpha() else 2


def extract_live_answer(
    bench: str,
    raw: str,
    question: str = "",
    options: dict[str, str] | None = None,
) -> str | None:
    """Run the repo's exact unified evaluator (`src.core.evaluator.evaluate`)."""
    opts = options or ({k: k for k in "ABCDE"} if bench == "commonsenseqa" else {})
    length = _infer_last_letter_length(question, raw) if bench == "last_letter" else 0
    sample = Sample("live", question, "", opts, length=length)
    gen = GenerationResult(raw=raw, input_tokens=0, output_tokens=0, truncated=False, seconds=0.0, batch_size=1, peak_mib=[])
    return repo_evaluate(bench, sample, gen).answer


def get_pinned_model_spec(size: str) -> tuple[str, str]:
    """Return (model_id, revision) pinned in configs/base.yaml."""
    from src.core.config import read_config
    cfg = read_config("configs/full_experiment.yaml")
    if size not in cfg["model_revisions"]:
        raise ValueError(f"Unknown model size '{size}'. Available: {list(cfg['model_revisions'])}")
    return f"Qwen/Qwen2.5-{size}", cfg["model_revisions"][size]


def load_qwen_base_model(size: str):
    """Load pinned Qwen2.5 Base model on CUDA (4-bit NF4 / fp16) or CPU (fp32)."""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Chưa cài `torch` và `transformers` trong môi trường hiện tại. "
            "Cài bằng `pip install -r requirements.txt` nếu muốn bật Live Q&A."
        ) from exc

    model_id, rev = get_pinned_model_spec(size)
    kwargs = dict(revision=rev, trust_remote_code=False)
    try:
        tok = AutoTokenizer.from_pretrained(model_id, padding_side="left", local_files_only=True, **kwargs)
        offline_kwargs = dict(**kwargs, local_files_only=True)
    except Exception:
        tok = AutoTokenizer.from_pretrained(model_id, padding_side="left", **kwargs)
        offline_kwargs = kwargs
    tok.pad_token = tok.eos_token

    if torch.cuda.is_available():
        try:
            from transformers import BitsAndBytesConfig
            quant = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=torch.float16,
            )
            model = AutoModelForCausalLM.from_pretrained(
                model_id, torch_dtype=torch.float16, device_map="auto", quantization_config=quant, **offline_kwargs
            ).eval()
            device_label = f"CUDA 4-bit NF4 ({torch.cuda.get_device_name(0)})"
        except Exception:
            model = AutoModelForCausalLM.from_pretrained(
                model_id, torch_dtype=torch.float16, device_map="auto", **offline_kwargs
            ).eval()
            device_label = f"CUDA fp16 ({torch.cuda.get_device_name(0)})"
    else:
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float32, **offline_kwargs).eval()
        device_label = "CPU fp32"

    return model, tok, device_label


def run_live_comparison(
    model,
    tokenizer,
    bench: str,
    question: str,
    options: dict[str, str] | None = None,
    max_new_tokens_std: int = 48,
    max_new_tokens_cot: int = 192,
    timeout_sec: float = 20.0,
) -> dict[str, Any]:
    """Generate Standard vs CoT side-by-side using greedy decoding, NEXT_QUESTION stop, and max_time timeout."""
    import torch
    from transformers import StoppingCriteria, StoppingCriteriaList

    prompts = build_live_prompts(bench, question)
    device = model.get_input_embeddings().weight.device
    outputs: dict[str, Any] = {}

    for method, max_toks in (("standard", max_new_tokens_std), ("cot", max_new_tokens_cot)):
        enc = tokenizer([prompts[method]], return_tensors="pt", add_special_tokens=False).to(device)
        width = enc.input_ids.shape[1]

        class StopOnNextQ(StoppingCriteria):
            def __call__(self, input_ids, scores, **kwargs):
                tail = tokenizer.decode(input_ids[0, -1:], skip_special_tokens=True)
                if ":" in tail:
                    gen = tokenizer.decode(input_ids[0, width:], skip_special_tokens=True)
                    if NEXT_QUESTION.search(gen):
                        return torch.tensor([True], device=input_ids.device)
                return torch.tensor([False], device=input_ids.device)

        t0 = time.monotonic()
        with torch.inference_mode():
            seq = model.generate(
                **enc,
                do_sample=False,
                num_beams=1,
                max_new_tokens=max_toks,
                max_time=timeout_sec,
                use_cache=True,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
                stopping_criteria=StoppingCriteriaList([StopOnNextQ()]),
            )
        elapsed = time.monotonic() - t0
        raw_decoded = tokenizer.decode(seq[0, width:], skip_special_tokens=True)
        trimmed = trim_block(raw_decoded)
        pred = extract_live_answer(bench, trimmed, question=question, options=options)
        outputs[method] = {
            "raw": trimmed,
            "pred": pred,
            "seconds": round(elapsed, 2),
        }
    return outputs
