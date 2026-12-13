"""Build a team report on CPU from the three member exports, without merging checkpoints."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from analysis.report import render
from src.core.checkpoint import digest, packed
from src.core.config import read_config, token_limit
from src.core.evaluator import evaluate
from src.core.interfaces import GenerationResult, Sample
from src.core.prompt_builder import build
from src.experiment_runner import code_hash

ROLES = {frozenset(["gsm8k"]): "arithmetic", frozenset(["commonsenseqa"]): "commonsense",
         frozenset(["last_letter", "coin_flip"]): "symbolic"}


def verified_files(zip_path):
    """Read only the manifest, main records, failures and log; ZIP CRC and SHA guard transfers."""
    required = {"manifest.json", "events.jsonl",
                "report/predictions.jsonl", "report/technical_errors.jsonl"}
    with ZipFile(zip_path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or not required.union({"export.json"}).issubset(names):
            raise ValueError(f"{zip_path}: expected a results ZIP with unique file names")
        index = json.loads(archive.read("export.json"))
        if index["format"] != 1 or set(index["sha256"]) != set(names)-{"export.json"}:
            raise ValueError(f"{zip_path}: incomplete export index")
        data = {}
        for name, expected in index["sha256"].items():
            content = archive.read(name)
            if sha256(content).hexdigest() != expected:
                raise ValueError(f"{zip_path}: checksum mismatch in {name}")
            if name in required:
                data[name] = content
        return data


# Fingerprint of the original 57-file release. Its checkpoints can be exported
# with REPORT_ONLY on CPU; keep this protocol separate from fresh runs.
LEGACY_ENGINE = "a5f35ce5bee36ae7f8a92975f66701f002ae201386d70bbea6bb20dfdcf11804"


def settings_for_export(cfg, version, current):
    if version == current:
        return cfg
    if version != LEGACY_ENGINE:
        raise ValueError("Unknown engine revision; use matching integrated source")
    legacy = dict(cfg, pilot_per_cell=4)
    legacy.pop("pilot_batch_caps", None)
    legacy["benchmarks"] = {}
    for name, spec in cfg["benchmarks"].items():
        std, cot = (token_limit(spec, method) for method in ("standard", "cot"))
        if std != cot:
            raise ValueError("Legacy protocol used a common token limit")
        legacy["benchmarks"][name] = dict(spec, max_new_tokens=std)
    return legacy


def check_manifest(manifest, cfg, source_hash):
    if manifest["hash"] != digest({k: v for k, v in manifest.items() if k != "hash"}):
        raise ValueError("Damaged manifest")
    settings = manifest["settings"]
    included = frozenset(manifest["sets"])
    if included not in ROLES:
        raise ValueError(f"Expected a member export, found {sorted(included)}")
    expected = dict(cfg, benchmarks={b: cfg["benchmarks"][b] for b in included})
    if settings["engine"] != source_hash or settings["config"] != expected:
        raise ValueError(
            "Incompatible code/configuration; use the same integrated source and YAML files")
    lookup = {}
    for bench, parts in manifest["sets"].items():
        all_ids = [s["id"] for items in parts.values() for s in items]
        if set(parts) != {"main", "pilot", "smoke"} or len(all_ids) != len(set(all_ids)):
            raise ValueError(f"Duplicate IDs or missing partition in {bench}")
        if len(parts["main"]) != cfg["benchmarks"][bench]["n"]:
            raise ValueError(f"Wrong planned sample count in {bench}")
        lookup[bench] = {s["id"]: Sample(**s) for s in parts["main"]}
    return ROLES[included], lookup


def check_rows(data, manifest, cfg, lookup):
    rows, failures = [], []
    seen = set()
    for name, failed in (("predictions", False), ("technical_errors", True)):
        for line in data[f"report/{name}.jsonl"].splitlines():
            r = json.loads(line)
            b, m, method, sid = (r[k] for k in ("bench", "model", "method", "id"))
            key = (b, m, method, sid)
            if (key in seen or b not in lookup or sid not in lookup[b] or
                    m not in cfg["benchmarks"][b]["priorities"] or method not in cfg["methods"]):
                raise ValueError(f"Unexpected or duplicate observation: {key}")
            seen.add(key)
            spec = cfg["benchmarks"][b]
            sample = lookup[b][sid]
            meta = dict(phase="main", configuration_hash=manifest["hash"], model_id="Qwen/Qwen2.5-"+m,
                        model_revision=cfg["model_revisions"][m], dataset=spec["dataset"],
                        dataset_revision=spec["revision"], split=spec["split"], seed=cfg["seed"], **asdict(sample))
            if any(r.get(k) != v for k, v in meta.items()):
                raise ValueError(f"Observation metadata disagrees with manifest: {key}")
            if failed:
                if r.get("status") not in {"model_load_error", "inference_error"}:
                    raise ValueError(f"Unexpected failure status: {key}")
                failures.append(r)
                continue
            decoding = dict(do_sample=False, num_beams=1,
                            max_new_tokens=token_limit(spec, method), use_cache=True)
            if (r["prompt"] != build(b, sample, method, spec["shots"]) or r["decoding"] != decoding or
                    r["quantization"] != cfg["quantization"] or r["compute_dtype"] != cfg["dtype"]):
                raise ValueError(f"Incompatible prompt or generation settings: {key}")
            gen = GenerationResult(**{k: r[k] for k in GenerationResult.__dataclass_fields__})
            scored = evaluate(b, sample, gen)
            if any(r.get(k) != v for k, v in asdict(scored).items()):
                raise ValueError(f"Saved evaluation does not match evaluator: {key}")
            rows.append(r)
    return rows, failures


def merge(inputs, output):
    cfg = read_config()
    engine = code_hash()
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError("Use a new output directory: "+str(output))
    output.parent.mkdir(parents=True, exist_ok=True)
    rows, failures, sets, origins = [], [], {}, {}
    protocol = None
    software = None
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp)/"team"
        stage.mkdir()
        for bundle in inputs:
            data = verified_files(bundle)
            manifest = json.loads(data["manifest.json"])
            source = manifest["settings"]["engine"]
            active_cfg = settings_for_export(cfg, source, engine)
            role, lookup = check_manifest(manifest, active_cfg, source)
            env = manifest["settings"]["environment"]
            stack = {k: env.get(k) for k in ("python", "torch", "cuda", "packages")}
            if protocol is not None and (protocol != source or software != stack):
                raise ValueError("Different generation protocol or software versions across members")
            protocol, software = source, stack
            if role in origins:
                raise ValueError(
                    f"Two exports cover the same role: {role}. Select one latest export per role.")
            observations, errors = check_rows(data, manifest, active_cfg, lookup)
            rows.extend(observations)
            failures.extend(errors)
            sets.update(manifest["sets"])
            src = stage/"sources"/role
            src.mkdir(parents=True)
            (src/"manifest.json").write_bytes(data["manifest.json"])
            (src/"events.jsonl").write_bytes(data["events.jsonl"])
            origins[role] = dict(file=Path(bundle).name, manifest_hash=manifest["hash"], n=len(observations),
                                 errors=len(errors), environment=manifest["settings"]["environment"],
                                 sample_hashes={b: digest(parts["main"]) for b, parts in manifest["sets"].items()})
        if set(origins) != set(ROLES.values()):
            raise ValueError("Supply exactly one results ZIP for each of the three members")
        report_dir = stage/"report"
        report_dir.mkdir()
        for filename, data in (("predictions.jsonl", rows), ("technical_errors.jsonl", failures)):
            ordered = sorted(data, key=lambda r: (r["bench"], r["model"], r["method"], r["id"]))
            (report_dir/filename).write_text("".join(packed(r)+"\n" for r in ordered), encoding="utf-8")
        summaries = render(report_dir, cfg, sets, rows, failures)
        envs = {packed(v["environment"]) for v in origins.values()}
        metadata = dict(sources=origins, engine=protocol, reporting_engine=engine, heterogeneous_environments=len(envs) > 1,
                        planned=sum(r["planned"] for r in summaries), evaluated=len(rows),
                        complete=all(r["complete"] for r in summaries))
        (stage/"team_manifest.json").write_text(json.dumps(metadata,
                                                           indent=2, ensure_ascii=False), encoding="utf-8")
        stage.rename(output)
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs=3, type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    meta = merge(args.results, args.out)
    print(f"{meta['evaluated']}/{meta['planned']} main observations, complete={meta['complete']}. {args.out}")
    if meta["heterogeneous_environments"]:
        print("Các phiên có phần cứng/phần mềm khác nhau; xem team_manifest.json khi so tốc độ và VRAM.")


if __name__ == "__main__":
    main()
