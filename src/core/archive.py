import os
from pathlib import Path
import tempfile
import shutil
from zipfile import ZipFile, ZIP_DEFLATED


def snapshot(folder):
    folder = Path(folder).resolve()
    target = folder.parent/(folder.name+"-checkpoint.zip")
    tmp = target.with_suffix(".tmp")
    with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=3) as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.name != "writer.lock" and not p.name.endswith(("-journal", "-wal", "-shm")):
                z.write(p, p.relative_to(folder))
    os.replace(tmp, target)
    return target


def restore(archive, folder):
    folder = Path(folder).resolve()
    if folder.exists() and any(folder.iterdir()):
        raise ValueError("Restore into an empty or new output directory")
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/"stage"
        stage.mkdir()
        archive = Path(archive)
        if archive.is_dir():
            for name in ("manifest.json", "checkpoint.sqlite3"):
                if not (archive/name).is_file():
                    raise ValueError(f"Missing checkpoint file: {name}")
            for name in ("manifest.json", "checkpoint.sqlite3", "events.jsonl", "pilot_budget.csv"):
                if (archive/name).is_file():
                    shutil.copy2(archive/name, stage/name)
        else:
            with ZipFile(archive) as z:
                if not {"manifest.json", "checkpoint.sqlite3"} <= set(z.namelist()):
                    raise ValueError("Select the checkpoint ZIP, not the source ZIP")
                for info in z.infolist():
                    target = (stage/info.filename).resolve()
                    if not target.is_relative_to(stage) or "\\" in info.filename:
                        raise ValueError("Invalid archive path")
                    z.extract(info, stage)
        if folder.exists():
            folder.rmdir()
        os.replace(stage, folder)


def export_results(folder):
    """Publish a self-contained analysis bundle separately from the resumable checkpoint."""
    from hashlib import sha256
    import json
    folder = Path(folder).resolve()
    target = folder.parent / (folder.name + "-results.zip")
    tmp = target.with_suffix(".tmp")
    files = [folder / "manifest.json", folder / "events.jsonl", folder / "pilot_budget.csv"]
    files.extend(sorted((folder / "report").rglob("*")))
    hashes = {}
    with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=3) as archive:
        for path in files:
            if path.is_file():
                name = path.relative_to(folder).as_posix()
                data = path.read_bytes()
                hashes[name] = sha256(data).hexdigest()
                archive.writestr(name, data)
        archive.writestr("export.json", json.dumps({"format":1,"sha256":hashes}, sort_keys=True))
    os.replace(tmp, target)
    return target
