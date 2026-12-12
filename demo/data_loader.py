"""Offline data loader for the CK_HTTM 5-minute defense demo.

Priority order:
1. Real data in `team_report/report/` (CSVs) and `demo/data/` (`samples.jsonl`, `pinned.json`).
2. Automatic fallback to `demo/data/mock/` with `is_mock = True` so the UI displays
   a prominent red warning banner and prevents accidental mock presentation.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT_DIR = REPO_ROOT / "team_report" / "report"
LOCAL_REPORT_DIR = REPO_ROOT / "local" / "result" / "report"
DEFAULT_DEMO_DATA_DIR = REPO_ROOT / "demo" / "data"
MOCK_DATA_DIR = DEFAULT_DEMO_DATA_DIR / "mock"


@dataclass
class DemoBundle:
    is_mock: bool
    source_label: str
    accuracy_df: pd.DataFrame | None = None
    paired_df: pd.DataFrame | None = None
    paper_df: pd.DataFrame | None = None
    ood_df: pd.DataFrame | None = None
    calculator_df: pd.DataFrame | None = None
    error_counts_df: pd.DataFrame | None = None
    samples: list[dict[str, Any]] = field(default_factory=list)
    pinned: dict[str, Any] = field(default_factory=dict)
    missing_files: list[str] = field(default_factory=list)
    empty_files: list[str] = field(default_factory=list)


def _read_csv_safe(path: Path, missing: list[str], empty: list[str]) -> pd.DataFrame | None:
    if not path.is_file():
        missing.append(str(path))
        return None
    if path.stat().st_size == 0:
        empty.append(str(path))
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        empty.append(str(path))
        return pd.DataFrame()
    except Exception:
        missing.append(f"{path} (read error)")
        return None


def _read_jsonl_safe(path: Path, missing: list[str]) -> list[dict[str, Any]]:
    if not path.is_file():
        missing.append(str(path))
        return []
    rows: list[dict[str, Any]] = []
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    except Exception:
        missing.append(f"{path} (read error)")
        return []
    return rows


def _read_json_safe(path: Path, missing: list[str]) -> dict[str, Any]:
    if not path.is_file():
        missing.append(str(path))
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        missing.append(f"{path} (read error)")
        return {}


def _has_real_data(report_dir: Path, demo_data_dir: Path) -> bool:
    return (
        (report_dir / "accuracy_completion.csv").is_file()
        or (demo_data_dir / "samples.jsonl").is_file()
        or (report_dir / "predictions.jsonl").is_file()
    )


def _contains_mock_marker(bundle: DemoBundle) -> bool:
    if bundle.pinned.get("is_mock") is True or str(bundle.pinned.get("source", "")).upper() == "MOCK":
        return True
    for df in (bundle.accuracy_df, bundle.paired_df, bundle.paper_df, bundle.ood_df, bundle.calculator_df):
        if df is not None and not df.empty:
            if df.astype(str).apply(lambda col: col.str.contains("MOCK", case=False, na=False)).any().any():
                return True
    if any("MOCK" in json.dumps(s, ensure_ascii=False).upper() for s in bundle.samples):
        return True
    return False


def _load_samples_with_fallback_predictions(
    report_dir: Path,
    demo_data_dir: Path,
    missing: list[str],
) -> list[dict[str, Any]]:
    """Prefer pre-built demo/data/samples.jsonl; otherwise pair report_dir/predictions.jsonl on the fly."""
    samples_file = demo_data_dir / "samples.jsonl"
    if samples_file.is_file():
        return _read_jsonl_safe(samples_file, missing)
    preds_file = report_dir / "predictions.jsonl"
    if preds_file.is_file():
        from demo.build_data import pair_prediction_records
        raw_rows = _read_jsonl_safe(preds_file, missing)
        return pair_prediction_records(raw_rows)
    missing.append(str(samples_file))
    return []


def load_demo_bundle(
    report_dir: Path | str = DEFAULT_REPORT_DIR,
    demo_data_dir: Path | str = DEFAULT_DEMO_DATA_DIR,
    allow_mock_fallback: bool = True,
) -> DemoBundle:
    """Load real experiment artifacts if present; otherwise fall back to mock data."""
    r_dir = Path(report_dir)
    d_dir = Path(demo_data_dir)
    missing: list[str] = []
    empty: list[str] = []

    if _has_real_data(r_dir, d_dir):
        bundle = DemoBundle(
            is_mock=False,
            source_label=f"REAL ({r_dir})",
            accuracy_df=_read_csv_safe(r_dir / "accuracy_completion.csv", missing, empty),
            paired_df=_read_csv_safe(r_dir / "paired_comparison.csv", missing, empty),
            paper_df=_read_csv_safe(r_dir / "paper_comparison.csv", missing, empty),
            ood_df=_read_csv_safe(r_dir / "symbolic_ood_drop.csv", missing, empty),
            calculator_df=_read_csv_safe(r_dir / "calculator" / "accuracy.csv", missing, empty),
            error_counts_df=_read_csv_safe(r_dir / "error_counts.csv", missing, empty),
            samples=_load_samples_with_fallback_predictions(r_dir, d_dir, missing),
            pinned=_read_json_safe(d_dir / "pinned.json", missing),
            missing_files=missing,
            empty_files=empty,
        )
        if _contains_mock_marker(bundle):
            bundle.is_mock = True
            bundle.source_label = "MOCK_MARKER_DETECTED_IN_REAL_DIR"
        return bundle

    if not allow_mock_fallback:
        missing.extend([str(r_dir / "accuracy_completion.csv"), str(d_dir / "samples.jsonl")])
        return DemoBundle(is_mock=False, source_label="MISSING_REAL_DATA", missing_files=missing)

    m_dir = MOCK_DATA_DIR
    return DemoBundle(
        is_mock=True,
        source_label=f"MOCK ({m_dir})",
        accuracy_df=_read_csv_safe(m_dir / "accuracy_completion.csv", missing, empty),
        paired_df=_read_csv_safe(m_dir / "paired_comparison.csv", missing, empty),
        paper_df=None,
        ood_df=_read_csv_safe(m_dir / "symbolic_ood_drop.csv", missing, empty),
        calculator_df=_read_csv_safe(m_dir / "calculator" / "accuracy.csv", missing, empty),
        error_counts_df=None,
        samples=_read_jsonl_safe(m_dir / "samples.jsonl", missing),
        pinned=_read_json_safe(m_dir / "pinned.json", missing),
        missing_files=missing,
        empty_files=empty,
    )


def check_ready_for_submission(
    report_dir: Path | str = DEFAULT_REPORT_DIR,
    demo_data_dir: Path | str = DEFAULT_DEMO_DATA_DIR,
) -> tuple[bool, list[str]]:
    """Pre-submission guard: fails if demo is still using mock data or contains MOCK markers."""
    bundle = load_demo_bundle(report_dir, demo_data_dir, allow_mock_fallback=True)
    issues: list[str] = []
    if bundle.is_mock:
        issues.append("Demo is currently falling back to MOCK data (missing real team_report/ or demo/data/).")
    for name, df in [
        ("accuracy_completion.csv", bundle.accuracy_df),
        ("paired_comparison.csv", bundle.paired_df),
        ("paper_comparison.csv", bundle.paper_df),
        ("symbolic_ood_drop.csv", bundle.ood_df),
        ("calculator/accuracy.csv", bundle.calculator_df),
    ]:
        if df is not None and not df.empty:
            if df.astype(str).apply(lambda col: col.str.contains("MOCK", case=False, na=False)).any().any():
                issues.append(f"{name} still contains 'MOCK' markers.")
    if any("MOCK" in json.dumps(s, ensure_ascii=False).upper() for s in bundle.samples):
        issues.append("samples.jsonl still contains 'MOCK' markers.")
    return (len(issues) == 0), issues
