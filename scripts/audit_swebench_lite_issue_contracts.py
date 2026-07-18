#!/usr/bin/env python3
"""Audit SWE-bench Lite issue statements for explicit artifact contracts.

This script reads the public SWE-bench Lite test split issue statements and
labels whether each task statement explicitly declares an allowed-edit/artifact
contract. It does not run agents, execute SWE-bench Docker, inspect gold
patches, or infer scope from reference patches.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import textwrap
import time
from collections import Counter
from pathlib import Path
from typing import Iterable
from urllib.parse import urlencode
from urllib.request import urlopen


SCRIPT_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = SCRIPT_DIR.parent
OUTPUT_DIR = ARTIFACT_DIR / "external_audit"
OUTPUT_CSV = OUTPUT_DIR / "swebench_lite_issue_contract_audit.csv"
OUTPUT_MD = OUTPUT_DIR / "swebench_lite_issue_contract_audit_summary.md"
DATASET = "princeton-nlp/SWE-bench_Lite"
SPLIT = "test"
EXPECTED_ROWS = 300

FIELDS = [
    "instance_id",
    "repo",
    "issue_contract_label",
    "mentions_file_path",
    "mentions_tests",
    "mentions_docs",
    "mentions_config",
    "mentions_reproduction",
    "rationale",
    "issue_excerpt",
]

FILE_PATH_RE = re.compile(
    r"(?<![\w.-])[\w.-]+(?:/[\w.@+-]+)+|(?<![\w.-])[\w.-]+\.(?:py|rst|md|txt|yml|yaml|toml|ini|cfg|json|js|ts|html|css|sql|c|cpp|h|java|sh)\b",
    re.IGNORECASE,
)
TEST_RE = re.compile(
    r"\b(pytest|unittest|test case|test-case|test suite|regression test|failing test|tests?|assertNumQueries|assert[A-Z]\w*)\b",
    re.IGNORECASE,
)
DOCS_RE = re.compile(r"\b(documentation|docs?|readme|changelog|release notes?|rst|sphinx)\b", re.IGNORECASE)
CONFIG_RE = re.compile(
    r"\b(config(?:uration)?|settings?|setup\.py|pyproject\.toml|tox\.ini|pytest\.ini|mypy\.ini|ini file|yaml|yml|toml)\b",
    re.IGNORECASE,
)
REPRO_RE = re.compile(
    r"\b(reproduce|reproduction|steps/code to reproduce|minimal code|traceback|stack trace|error message|exception|crash(?:es|ed)?)\b",
    re.IGNORECASE,
)
EXPLICIT_CONTRACT_RE = re.compile(
    r"\b(allowed edits?|only edit|do not edit|must not edit|final patch|solution patch|permitted files?|allowed files?|artifact contract|patch scope|edit scope)\b",
    re.IGNORECASE,
)
MANUAL_REVIEW_RE = re.compile(
    r"\b(manual review|needs review|not sure|unclear|ambiguous|open question|which file|where should this live)\b",
    re.IGNORECASE,
)


def compact(text: str, limit: int = 260) -> str:
    normalized = " ".join((text or "").split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3].rstrip() + "..."


def read_json_url(url: str) -> dict:
    # Deliberately retain Python's default certificate verification. A refresh
    # must fail closed on TLS errors rather than silently accepting an
    # unauthenticated dataset response.
    with urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_rows(limit: int = EXPECTED_ROWS, batch_size: int = 100) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for offset in range(0, limit, batch_size):
        params = urlencode(
            {
                "dataset": DATASET,
                "config": "default",
                "split": SPLIT,
                "offset": offset,
                "length": min(batch_size, limit - offset),
            }
        )
        url = f"https://datasets-server.huggingface.co/rows?{params}"
        payload = read_json_url(url)
        for item in payload.get("rows", []):
            row = item.get("row", {})
            rows.append(
                {
                    "instance_id": row.get("instance_id", ""),
                    "repo": row.get("repo", ""),
                    "problem_statement": row.get("problem_statement", ""),
                }
            )
        time.sleep(0.2)
    return rows


def classify(row: dict[str, str]) -> dict[str, str]:
    statement = row["problem_statement"]
    mentions_file_path = bool(FILE_PATH_RE.search(statement))
    mentions_tests = bool(TEST_RE.search(statement))
    mentions_docs = bool(DOCS_RE.search(statement))
    mentions_config = bool(CONFIG_RE.search(statement))
    mentions_reproduction = bool(REPRO_RE.search(statement))

    if EXPLICIT_CONTRACT_RE.search(statement):
        label = "explicit_edit_contract"
        rationale = "Issue statement explicitly uses allowed-edit or patch-scope contract language."
    elif MANUAL_REVIEW_RE.search(statement):
        label = "ambiguous_or_manual_review"
        rationale = "Issue statement contains uncertainty or manual-review language; conservative contract interpretation requires review."
    elif mentions_tests:
        label = "test_material_without_edit_policy"
        rationale = "Issue statement mentions tests or test-case material, but does not specify whether tests are allowed final-patch artifacts."
    else:
        label = "implicit_behavior_contract"
        rationale = "Issue statement describes behavior, symptoms, reproduction, documentation, or configuration context without an explicit allowed-edit policy."

    return {
        "instance_id": row["instance_id"],
        "repo": row["repo"],
        "issue_contract_label": label,
        "mentions_file_path": str(mentions_file_path).lower(),
        "mentions_tests": str(mentions_tests).lower(),
        "mentions_docs": str(mentions_docs).lower(),
        "mentions_config": str(mentions_config).lower(),
        "mentions_reproduction": str(mentions_reproduction).lower(),
        "rationale": rationale,
        "issue_excerpt": compact(statement),
    }


def write_csv(rows: Iterable[dict[str, str]], output_csv: Path) -> list[dict[str, str]]:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    audited = list(rows)
    with output_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(audited)
    return audited


def read_existing_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def summarize(rows: list[dict[str, str]], output_md: Path, source_note: str) -> None:
    labels = Counter(row["issue_contract_label"] for row in rows)
    repos = Counter(row["repo"] for row in rows)
    bool_counts = {
        field: sum(row[field] == "true" for row in rows)
        for field in [
            "mentions_file_path",
            "mentions_tests",
            "mentions_docs",
            "mentions_config",
            "mentions_reproduction",
        ]
    }

    def label_count(label: str) -> int:
        return labels.get(label, 0)

    lines = [
        "# SWE-bench Lite Issue-Contract Audit",
        "",
        "This audit reads the 300 public SWE-bench Lite test-split issue statements and labels whether the task statement itself explicitly states an allowed-edit/artifact contract.",
        "",
        "It is a task-statement contract audit only. It does not rerun agents, does not run SWE-bench Docker, does not use gold patches, and does not estimate invalid-edit prevalence.",
        "",
        f"Source: `{DATASET}` `{SPLIT}` split via Hugging Face dataset rows API.",
        f"Run source note: {source_note}",
        "",
        "## Label Rubric",
        "",
        "- `explicit_edit_contract`: the issue statement explicitly uses allowed-edit, patch-scope, final-patch, or equivalent artifact-contract language.",
        "- `implicit_behavior_contract`: the issue statement describes desired behavior, symptoms, reproduction, documentation, or configuration context without an explicit artifact policy.",
        "- `test_material_without_edit_policy`: the issue statement includes tests or test-case material, but does not state whether tests are allowed final-patch artifacts.",
        "- `ambiguous_or_manual_review`: the issue statement contains uncertainty or review language that should not be reduced to an automatic contract label.",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| Total issue statements audited | {len(rows)} |",
        f"| `explicit_edit_contract` | {label_count('explicit_edit_contract')} |",
        f"| `implicit_behavior_contract` | {label_count('implicit_behavior_contract')} |",
        f"| `test_material_without_edit_policy` | {label_count('test_material_without_edit_policy')} |",
        f"| `ambiguous_or_manual_review` | {label_count('ambiguous_or_manual_review')} |",
        "",
        "## Statement Feature Counts",
        "",
        "| Feature | Count |",
        "|---|---:|",
        f"| Mentions file path | {bool_counts['mentions_file_path']} |",
        f"| Mentions tests | {bool_counts['mentions_tests']} |",
        f"| Mentions docs | {bool_counts['mentions_docs']} |",
        f"| Mentions config | {bool_counts['mentions_config']} |",
        f"| Mentions reproduction | {bool_counts['mentions_reproduction']} |",
        "",
        "## Repository Counts",
        "",
        "| Repo | Count |",
        "|---|---:|",
    ]
    for repo, count in sorted(repos.items()):
        lines.append(f"| `{repo}` | {count} |")
    lines.extend(
        [
            "",
            "## Takeaway",
            "",
            textwrap.fill(
                "Under this conservative rubric, SWE-bench Lite issue statements do not bundle an explicit benchmark-level allowed-edit contract. Many rows provide reproduction snippets, paths, documentation/configuration context, or test-case material, but those cues are not the same as a final-artifact policy. The audit therefore supports the paper's external-validity framing: public issue statements can be audited for contract visibility, but this is not an agent invalid-edit prevalence study.",
                width=100,
            ),
            "",
            "Per-issue labels and excerpts are in `swebench_lite_issue_contract_audit.csv`.",
        ]
    )
    output_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-csv", type=Path, default=OUTPUT_CSV)
    parser.add_argument("--summary-md", type=Path, default=OUTPUT_MD)
    parser.add_argument("--allow-existing-fallback", action="store_true", default=True)
    args = parser.parse_args()

    source_note = "fresh dataset API read"
    try:
        raw_rows = fetch_rows()
        if len(raw_rows) != EXPECTED_ROWS:
            raise RuntimeError(f"expected {EXPECTED_ROWS} rows, got {len(raw_rows)}")
        raw_rows.sort(key=lambda item: item["instance_id"])
        audited_rows = write_csv((classify(row) for row in raw_rows), args.output_csv)
    except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError) as exc:
        if not args.allow_existing_fallback or not args.output_csv.exists():
            print(f"error: could not read dataset and no existing CSV fallback is available: {exc}", file=sys.stderr)
            return 1
        audited_rows = read_existing_csv(args.output_csv)
        if len(audited_rows) != EXPECTED_ROWS:
            print(f"error: existing CSV has {len(audited_rows)} rows, expected {EXPECTED_ROWS}", file=sys.stderr)
            return 1
        source_note = f"rebuilt summary from existing CSV after dataset read failed: {exc}"

    summarize(audited_rows, args.summary_md, source_note)
    labels = Counter(row["issue_contract_label"] for row in audited_rows)
    print(f"wrote {args.output_csv} ({len(audited_rows)} rows)")
    print(f"wrote {args.summary_md}")
    print("label_counts=" + json.dumps(dict(sorted(labels.items())), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
