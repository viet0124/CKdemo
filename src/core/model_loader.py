from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
import gc
import os
import platform
import shutil
import tempfile
import time


def environment():
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("Bật GPU trong Kaggle Settings trước khi chạy inference.")
    return dict(python=platform.python_version(), torch=str(torch.__version__), cuda=torch.version.cuda,
                packages={p: version(p) for p in ("transformers", "accelerate",
                                                  "bitsandbytes", "datasets", "huggingface-hub")},
                gpus=[dict(name=torch.cuda.get_device_name(i), mib=torch.cuda.get_device_properties(i).total_memory//2**20)
                      for i in range(torch.cuda.device_count())],
                ram_bytes=os.sysconf("SC_PAGE_SIZE")*os.sysconf("SC_PHYS_PAGES") if hasattr(os, "sysconf") else None)


def placement(free_bytes):
    if not free_bytes:
        raise ValueError("A CUDA GPU is required")
    return {i: f"{max(1, int(b/2**20)-1536)}MiB" for i, b in enumerate(free_bytes)}


@contextmanager
def open_model(size, cfg):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from .inference import Engine
    cache_root = Path(os.environ.get("CK_WEIGHT_TMP", tempfile.gettempdir()))
    cache_root.mkdir(parents=True, exist_ok=True)
    keep = os.environ.get("CK_KEEP_WEIGHTS") == "1"
    temp = None if keep else tempfile.TemporaryDirectory(prefix="ck-weights-", dir=cache_root)
    cache = str(cache_root / "ck-hf-cache") if keep else temp.name
    model = None
    engine = None
    try:
        model_id = "Qwen/Qwen2.5-" + size
        rev = cfg["model_revisions"][size]
        if cfg["dtype"] != "float16" or cfg["quantization"] != "nf4":
            raise ValueError("This backend implements NF4/float16 only")
        start = time.monotonic()
        # Full precision shards are downloaded before 4-bit loading.
        print(f"{model_id} | cache {cache} | free {shutil.disk_usage(cache_root).free/2**30:.1f} GiB", flush=True)
        kwargs = dict(revision=rev, cache_dir=cache, trust_remote_code=False)
        tok = AutoTokenizer.from_pretrained(model_id, padding_side="left", **kwargs)
        tok.pad_token = tok.eos_token
        quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type=cfg["quantization"],
                                   bnb_4bit_use_double_quant=cfg["double_quant"], bnb_4bit_compute_dtype=torch.float16)
        free = [torch.cuda.mem_get_info(i)[0] for i in range(torch.cuda.device_count())]
        model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float16, device_map="auto",
                                                     max_memory=placement(free), quantization_config=quant, **kwargs).eval()
        devices = getattr(model, "hf_device_map", {})
        if any(str(d) in {"cpu", "disk"} for d in devices.values()):
            raise RuntimeError(f"Model requires offload; device map = {devices}")
        engine = Engine(model, tok)
        engine.info = dict(load_seconds=time.monotonic()-start, device_map={k: str(v) for k, v in devices.items()},
                           parameters=model.num_parameters())
        yield engine
    finally:
        if engine is not None:
            engine.model = None
        del model, engine
        gc.collect()
        torch.cuda.empty_cache()
        if temp is not None:
            temp.cleanup()
