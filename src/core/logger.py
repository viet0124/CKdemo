import json
from datetime import datetime, timezone


def event(folder, name, **values):
    entry = dict(utc=datetime.now(timezone.utc).isoformat(), event=name, **values)
    with (folder / "events.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(name, *[f"{k}={v}" for k, v in values.items()], flush=True)
