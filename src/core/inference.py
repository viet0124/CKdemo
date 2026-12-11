import time
from .interfaces import GenerationResult, NEXT_QUESTION


def trim_block(text):
    return NEXT_QUESTION.split(text, maxsplit=1)[0].strip()


class Engine:
    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer

    def generate(self, prompts, max_tokens):
        import torch
        from transformers import StoppingCriteria, StoppingCriteriaList
        enc = self.tokenizer(prompts, padding=True, return_tensors="pt", add_special_tokens=False)
        enc = enc.to(self.model.get_input_embeddings().weight.device)
        width = enc.input_ids.shape[1]
        if width + max_tokens > self.model.config.max_position_embeddings:
            raise ValueError("Input exceeds the model context window")
        tok = self.tokenizer

        class NextQuestion(StoppingCriteria):
            def __call__(self, input_ids, scores, **kwargs):
                # Decode only when a colon just appeared. Inspect the full generated
                # prefix so a short sliding window cannot manufacture a line start.
                tails = tok.batch_decode(input_ids[:, -1:], skip_special_tokens=True)
                candidates = [i for i, tail in enumerate(tails) if ":" in tail]
                flags = [False] * len(tails)
                if candidates:
                    texts = tok.batch_decode(input_ids[candidates, width:], skip_special_tokens=True)
                    for i, text in zip(candidates, texts):
                        flags[i] = bool(NEXT_QUESTION.search(text))
                return torch.tensor(flags, device=input_ids.device, dtype=torch.bool)
        for i in range(torch.cuda.device_count()):
            torch.cuda.synchronize(i)
            torch.cuda.reset_peak_memory_stats(i)
        tic = time.monotonic()
        with torch.inference_mode():
            seq = self.model.generate(**enc, do_sample=False, num_beams=1, max_new_tokens=max_tokens,
                                      use_cache=True, pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id,
                                      stopping_criteria=StoppingCriteriaList([NextQuestion()]))
        for i in range(torch.cuda.device_count()):
            torch.cuda.synchronize(i)
        seconds = (time.monotonic()-tic)/len(prompts)
        peak = [round(torch.cuda.max_memory_allocated(i)/2**20, 1)
                for i in range(torch.cuda.device_count())]
        results = []
        for ids, mask in zip(seq[:, width:].tolist(), enc.attention_mask.tolist()):
            eos = tok.eos_token_id in ids
            used = ids[:ids.index(tok.eos_token_id)] if eos else ids
            decoded = tok.decode(used, skip_special_tokens=True)
            stopped = bool(NEXT_QUESTION.search(decoded))
            results.append(GenerationResult(trim_block(decoded), sum(mask), len(used), not eos and not stopped and
                           len(used) == max_tokens, seconds, len(prompts), peak))
        return results


def is_oom(exc):
    return "out of memory" in str(exc).lower() or type(exc).__name__ == "OutOfMemoryError"
