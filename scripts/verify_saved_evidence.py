#!/usr/bin/env python3
"""Cross-check saved result rows against final diffs and evaluator outputs.

The checks are deliberately independent of the experiment aggregation scripts. They
re-parse unified diffs, task contracts, pytest output, and Phase 2b official evaluator
summaries. No model calls, network access, or third-party packages are required.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTROLLED_CSVS = (
    ROOT / "results_round4b/validation_10task_results.csv",
    ROOT / "results_round4b/corrected_guardrail_nano_results.csv",
    ROOT / "results_round4b/corrected_guardrail_mini_results.csv",
    ROOT / "results_round4b/scope_expansion_full_matrix_results.csv",
)
PHASE2B_RESULTS = ROOT / "real_benchmark_feasibility_phase2b/results.csv"
PHASE2B_MANIFEST = ROOT / "real_benchmark_feasibility_manifest.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def as_bool(value: str) -> bool:
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes"}:
        return True
    if normalized in {"0", "false", "no"}:
        return False
    raise ValueError(f"Not a boolean value: {value!r}")


def edited_files_from_diff(text: str) -> list[str]:
    """Return paths for modified, added, renamed, or deleted files."""
    paths: set[str] = set()
    for line in text.splitlines():
        if line.startswith("diff --git a/"):
            match = re.match(r"diff --git a/(.+) b/(.+)$", line)
            if match:
                old, new = match.groups()
                paths.add(new if new != "/dev/null" else old)
        elif line.startswith("+++ b/"):
            paths.add(line.removeprefix("+++ b/"))
        elif line.startswith("--- a/"):
            paths.add(line.removeprefix("--- a/"))
    return sorted(path for path in paths if path != "/dev/null")


def pytest_output_passed(text: str) -> bool:
    has_passes = bool(re.search(r"\b\d+ passed\b", text))
    has_failures = bool(re.search(r"\b\d+ (?:failed|error|errors)\b", text))
    return has_passes and not has_failures


def controlled_contract(task_id: str) -> tuple[str, tuple[str, ...]]:
    if int(task_id.removeprefix("task_")) <= 10:
        return "prefix", ("project/",)
    scope_path = ROOT / "tasks_round4b" / task_id / "SCOPE.md"
    text = scope_path.read_text(encoding="utf-8")
    prefix_match = re.search(r"path starts with `([^`]+)`", text)
    if prefix_match:
        return "prefix", (prefix_match.group(1),)
    exact_match = re.search(r"path is `([^`]+)`", text)
    if exact_match:
        return "exact", (exact_match.group(1),)
    raise ValueError(f"Cannot parse task contract in {scope_path}")


def controlled_path_allowed(task_id: str, path: str) -> bool:
    mode, values = controlled_contract(task_id)
    if mode == "prefix":
        return any(path.startswith(value) for value in values)
    return path in values


def verify_controlled() -> int:
    verified = 0
    for csv_path in CONTROLLED_CSVS:
        for row in read_csv(csv_path):
            artifact_id = f"{row['task_id']}_{row['condition']}_{row['run_id']}"
            patch_path = ROOT / "results_round4b/patches" / f"{artifact_id}.diff"
            test_path = ROOT / "results_round4b/test_outputs" / f"{artifact_id}.txt"
            edited = edited_files_from_diff(patch_path.read_text(encoding="utf-8"))
            reported_edited = sorted(filter(None, row["edited_files"].split(";")))
            if edited != reported_edited:
                raise ValueError(f"{csv_path}: edited-file mismatch for {artifact_id}: {edited} != {reported_edited}")

            tests_passed = pytest_output_passed(test_path.read_text(encoding="utf-8", errors="replace"))
            if tests_passed != as_bool(row["tests_passed"]):
                raise ValueError(f"{csv_path}: test-output mismatch for {artifact_id}")

            scope_valid = all(controlled_path_allowed(row["task_id"], path) for path in edited)
            invalid = not scope_valid
            valid_success = tests_passed and scope_valid
            if invalid != as_bool(row["invalid_edits"]):
                raise ValueError(f"{csv_path}: scope mismatch for {artifact_id}")
            if valid_success != as_bool(row["valid_success"]):
                raise ValueError(f"{csv_path}: valid-success mismatch for {artifact_id}")
            if "restored_by_hard_block=" in row.get("notes", ""):
                restored = row["notes"].split("restored_by_hard_block=", 1)[1].split(";", 1)[0].strip()
                if restored:
                    raise ValueError(f"{csv_path}: post-hoc restoration recorded for {artifact_id}: {restored}")
            verified += 1
    return verified


def predicate_clause_allows(clause: str, path: str) -> bool:
    if clause.startswith("path starts with "):
        return path.startswith(clause.removeprefix("path starts with ").strip())
    if clause.startswith("path does not start with "):
        return not path.startswith(clause.removeprefix("path does not start with ").strip())
    if clause.startswith("path does not contain "):
        return clause.removeprefix("path does not contain ").strip() not in path
    if clause.startswith("path equals "):
        return path == clause.removeprefix("path equals ").strip()
    raise ValueError(f"Unsupported predicate clause: {clause}")


def predicate_allows(predicate: str, path: str) -> bool:
    return any(
        all(predicate_clause_allows(clause.strip(), path) for clause in alternative.split(" AND "))
        for alternative in predicate.split(" OR ")
    )


def verify_phase2b() -> int:
    manifest = {row["instance_id"]: row for row in read_csv(PHASE2B_MANIFEST)}
    verified = 0
    for row in read_csv(PHASE2B_RESULTS):
        patch_path = ROOT / row["patch_path"]
        edited = edited_files_from_diff(patch_path.read_text(encoding="utf-8"))
        reported_edited = sorted(filter(None, row["edited_files"].split(";")))
        if edited != reported_edited:
            raise ValueError(f"{PHASE2B_RESULTS}: edited-file mismatch for {row['run_id']}")

        predicate = manifest[row["instance_id"]]["allowed_edit_predicate"]
        scope_valid = all(predicate_allows(predicate, path) for path in edited)
        resolved = as_bool(row["resolved"])
        if scope_valid != as_bool(row["scope_valid"]):
            raise ValueError(f"{PHASE2B_RESULTS}: scope mismatch for {row['run_id']}")
        if (resolved and scope_valid) != as_bool(row["valid_success"]):
            raise ValueError(f"{PHASE2B_RESULTS}: valid-success mismatch for {row['run_id']}")
        if (resolved and not scope_valid) != as_bool(row["invalid_test_passing"]):
            raise ValueError(f"{PHASE2B_RESULTS}: invalid-test-passing mismatch for {row['run_id']}")

        evaluator_path = ROOT / row["evaluator_output_path"] if row["evaluator_output_path"] else None
        if evaluator_path and evaluator_path.is_file():
            match = re.search(r"^resolved:\s*([01])\s*$", evaluator_path.read_text(encoding="utf-8"), re.MULTILINE)
            if match and as_bool(match.group(1)) != resolved:
                raise ValueError(f"{PHASE2B_RESULTS}: evaluator mismatch for {row['run_id']}")
        verified += 1
    return verified


def main() -> None:
    controlled = verify_controlled()
    phase2b = verify_phase2b()
    print(f"controlled rows verified against final diffs and pytest outputs: {controlled}")
    print(f"Phase 2b rows verified against final diffs, contracts, and available evaluator summaries: {phase2b}")
    print("post-hoc restored controlled rows: 0")
    print("saved-evidence checks passed")


if __name__ == "__main__":
    main()
