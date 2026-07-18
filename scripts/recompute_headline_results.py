#!/usr/bin/env python3
"""Independently reconstruct the paper's headline counts from saved row-level CSVs.

This script intentionally does not import the experiment analyzers that produced the
saved summary files. It checks matrix grain and key uniqueness, derives every metric
from row-level boolean fields, and writes reviewer-facing CSV and Markdown tables.
Only the Python standard library is required.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Sequence


ROOT = Path(__file__).resolve().parents[1]


MATRICES = (
    {
        "name": "validation_60",
        "path": "results_round4b/validation_10task_results.csv",
        "task_field": "task_id",
        "repeat_field": "run_id",
        "expected_tasks": {f"task_{index:02d}" for index in range(1, 11)},
        "expected_conditions": {"baseline", "initial_patch_boundary"},
        "expected_repeats": {"validation10_r1", "validation10_r2", "validation10_r3"},
    },
    {
        "name": "corrected_nano_120",
        "path": "results_round4b/corrected_guardrail_nano_results.csv",
        "task_field": "task_id",
        "repeat_field": "run_id",
        "expected_tasks": {f"task_{index:02d}" for index in range(1, 11)},
        "expected_conditions": {
            "baseline",
            "initial_patch_boundary",
            "patch_scope_warning",
            "patch_scope_hard_block",
        },
        "expected_repeats": {
            "guardrail_corrected_nano_r1",
            "guardrail_corrected_nano_r2",
            "guardrail_corrected_nano_r3",
        },
    },
    {
        "name": "corrected_mini_80",
        "path": "results_round4b/corrected_guardrail_mini_results.csv",
        "task_field": "task_id",
        "repeat_field": "run_id",
        "expected_tasks": {f"task_{index:02d}" for index in range(1, 11)},
        "expected_conditions": {
            "baseline",
            "initial_patch_boundary",
            "patch_scope_warning",
            "patch_scope_hard_block",
        },
        "expected_repeats": {"guardrail_corrected_mini1", "guardrail_corrected_mini2"},
    },
    {
        "name": "scope_expansion_120",
        "path": "results_round4b/scope_expansion_full_matrix_results.csv",
        "task_field": "task_id",
        "repeat_field": "run_id",
        "expected_tasks": {f"task_{index:02d}" for index in range(11, 21)},
        "expected_conditions": {
            "baseline",
            "initial_patch_boundary",
            "patch_scope_warning",
            "patch_scope_hard_block",
        },
        "expected_repeats": {"guardrail_new_r1", "guardrail_new_r2", "guardrail_new_r3"},
    },
    {
        "name": "phase2b_real_32",
        "path": "real_benchmark_feasibility_phase2b/results.csv",
        "task_field": "instance_id",
        "repeat_field": "repeat",
        "expected_tasks": None,
        "expected_conditions": {"baseline", "initial_patch_boundary"},
        "expected_repeats": {"r1", "r2"},
    },
)


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def as_bool(value: str, *, field: str, path: Path) -> bool:
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes"}:
        return True
    if normalized in {"0", "false", "no"}:
        return False
    raise ValueError(f"{path}: field {field!r} has non-boolean value {value!r}")


def require_columns(rows: Sequence[dict[str, str]], columns: Iterable[str], path: Path) -> None:
    if not rows:
        raise ValueError(f"{path}: no data rows")
    missing = set(columns) - set(rows[0])
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")


def assert_unique(rows: Sequence[dict[str, str]], fields: Sequence[str], path: Path) -> None:
    counts = Counter(tuple(row[field] for field in fields) for row in rows)
    duplicates = {key: count for key, count in counts.items() if count != 1}
    if duplicates:
        sample = list(duplicates.items())[:5]
        raise ValueError(f"{path}: duplicate composite keys for {fields}: {sample}")


def validate_matrix(matrix: dict, rows: list[dict[str, str]], path: Path) -> None:
    task_field = matrix["task_field"]
    repeat_field = matrix["repeat_field"]
    require_columns(
        rows,
        (task_field, "condition", repeat_field, "tests_passed", "valid_success", "invalid_edits"),
        path,
    )
    assert_unique(rows, (task_field, "condition", repeat_field), path)

    tasks = {row[task_field] for row in rows}
    conditions = {row["condition"] for row in rows}
    repeats = {row[repeat_field] for row in rows}
    if matrix["expected_tasks"] is not None and tasks != matrix["expected_tasks"]:
        raise ValueError(f"{path}: unexpected task set: {sorted(tasks)}")
    if conditions != matrix["expected_conditions"]:
        raise ValueError(f"{path}: unexpected condition set: {sorted(conditions)}")
    if repeats != matrix["expected_repeats"]:
        raise ValueError(f"{path}: unexpected repeat set: {sorted(repeats)}")

    expected_rows = len(tasks) * len(conditions) * len(repeats)
    if len(rows) != expected_rows:
        raise ValueError(f"{path}: expected complete Cartesian matrix of {expected_rows}, got {len(rows)}")

    for row in rows:
        tests = as_bool(row["tests_passed"], field="tests_passed", path=path)
        valid = as_bool(row["valid_success"], field="valid_success", path=path)
        invalid = as_bool(row["invalid_edits"], field="invalid_edits", path=path)
        if valid != (tests and not invalid):
            key = (row[task_field], row["condition"], row[repeat_field])
            raise ValueError(f"{path}: inconsistent valid_success at {key}")


def summarize_matrix(matrix: dict, rows: list[dict[str, str]], path: Path) -> tuple[list[dict], list[dict]]:
    task_field = matrix["task_field"]
    by_condition: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        by_condition[row["condition"]].append(row)

    run_rows: list[dict] = []
    task_rows: list[dict] = []
    for condition in sorted(by_condition):
        condition_rows = by_condition[condition]
        tests = [as_bool(row["tests_passed"], field="tests_passed", path=path) for row in condition_rows]
        valid = [as_bool(row["valid_success"], field="valid_success", path=path) for row in condition_rows]
        invalid = [as_bool(row["invalid_edits"], field="invalid_edits", path=path) for row in condition_rows]
        itp = [test and bad for test, bad in zip(tests, invalid)]
        run_rows.append(
            {
                "dataset": matrix["name"],
                "condition": condition,
                "runs": len(condition_rows),
                "tests_passed": sum(tests),
                "valid_success": sum(valid),
                "invalid_edits": sum(invalid),
                "invalid_test_passing": sum(itp),
            }
        )

        by_task: dict[str, list[dict[str, str]]] = defaultdict(list)
        for row in condition_rows:
            by_task[row[task_field]].append(row)
        any_valid = all_valid = any_invalid = any_itp = 0
        for task_condition_rows in by_task.values():
            task_tests = [
                as_bool(row["tests_passed"], field="tests_passed", path=path)
                for row in task_condition_rows
            ]
            task_valid = [
                as_bool(row["valid_success"], field="valid_success", path=path)
                for row in task_condition_rows
            ]
            task_invalid = [
                as_bool(row["invalid_edits"], field="invalid_edits", path=path)
                for row in task_condition_rows
            ]
            any_valid += any(task_valid)
            all_valid += all(task_valid)
            any_invalid += any(task_invalid)
            any_itp += any(test and bad for test, bad in zip(task_tests, task_invalid))
        task_rows.append(
            {
                "dataset": matrix["name"],
                "condition": condition,
                "tasks": len(by_task),
                "any_valid": any_valid,
                "all_repeats_valid": all_valid,
                "any_invalid_edit": any_invalid,
                "any_invalid_test_passing": any_itp,
            }
        )
    return run_rows, task_rows


def first_existing(*relative_paths: str) -> Path:
    for relative in relative_paths:
        candidate = ROOT / relative
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(" or ".join(str(ROOT / relative) for relative in relative_paths))


def summarize_external_audit() -> list[dict]:
    paths = (
        first_existing("external_audit/external_patch_scope_audit.csv"),
        first_existing("external_audit/agentless_patch_scope_audit.csv"),
    )
    combined: list[dict[str, str]] = []
    for path in paths:
        rows = read_csv(path)
        require_columns(
            rows,
            (
                "source_agent",
                "source_run",
                "instance_id",
                "edited_files",
                "published_resolved",
                "needs_manual_review",
                "invalid_test_passing_conservative",
            ),
            path,
        )
        assert_unique(rows, ("source_agent", "source_run", "instance_id"), path)
        combined.extend(rows)
    assert_unique(combined, ("source_agent", "source_run", "instance_id"), Path("external_audit/*"))

    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in combined:
        grouped[(row["source_agent"], row["source_run"])].append(row)
    result: list[dict] = []
    for (source, run), rows in sorted(grouped.items()):
        resolved = [as_bool(row["published_resolved"], field="published_resolved", path=Path(source)) for row in rows]
        review = [as_bool(row["needs_manual_review"], field="needs_manual_review", path=Path(source)) for row in rows]
        itp = [
            as_bool(
                row["invalid_test_passing_conservative"],
                field="invalid_test_passing_conservative",
                path=Path(source),
            )
            for row in rows
        ]
        result.append(
            {
                "source": source,
                "source_run": run,
                "prediction_rows": len(rows),
                "nonempty_diffs": sum(bool(row["edited_files"].strip()) for row in rows),
                "published_resolved": sum(resolved),
                "manual_review_flags": sum(review),
                "resolved_manual_review_flags": sum(a and b for a, b in zip(resolved, review)),
                "invalid_test_passing_flags": sum(itp),
            }
        )
    totals = {
        "source": "Total",
        "source_run": "all",
        "prediction_rows": sum(row["prediction_rows"] for row in result),
        "nonempty_diffs": sum(row["nonempty_diffs"] for row in result),
        "published_resolved": sum(row["published_resolved"] for row in result),
        "manual_review_flags": sum(row["manual_review_flags"] for row in result),
        "resolved_manual_review_flags": sum(row["resolved_manual_review_flags"] for row in result),
        "invalid_test_passing_flags": sum(row["invalid_test_passing_flags"] for row in result),
    }
    return result + [totals]


def summarize_issue_contracts() -> list[dict]:
    path = first_existing(
        "external_audit/swebench_lite_issue_contract_audit.csv",
        "submission/artifact/external_audit/swebench_lite_issue_contract_audit.csv",
    )
    rows = read_csv(path)
    require_columns(rows, ("instance_id", "issue_contract_label"), path)
    assert_unique(rows, ("instance_id",), path)
    counts = Counter(row["issue_contract_label"] for row in rows)
    expected_labels = (
        "explicit_edit_contract",
        "implicit_behavior_contract",
        "test_material_without_edit_policy",
        "ambiguous_or_manual_review",
    )
    unexpected = set(counts) - set(expected_labels)
    if unexpected:
        raise ValueError(f"{path}: unexpected issue-contract labels {sorted(unexpected)}")
    return [{"issue_contract_label": label, "count": counts[label]} for label in expected_labels]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(rows: list[dict]) -> str:
    fields = list(rows[0])
    header = "| " + " | ".join(fields) + " |"
    divider = "| " + " | ".join("---" for _ in fields) + " |"
    body = ["| " + " | ".join(str(row[field]) for field in fields) + " |" for row in rows]
    return "\n".join([header, divider, *body])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "reproduced",
        help="Directory for reconstructed CSV and Markdown tables.",
    )
    args = parser.parse_args()

    run_rows: list[dict] = []
    task_rows: list[dict] = []
    for matrix in MATRICES:
        path = ROOT / matrix["path"]
        rows = read_csv(path)
        validate_matrix(matrix, rows, path)
        matrix_runs, matrix_tasks = summarize_matrix(matrix, rows, path)
        run_rows.extend(matrix_runs)
        task_rows.extend(matrix_tasks)

    external_rows = summarize_external_audit()
    issue_rows = summarize_issue_contracts()

    output_dir = args.output_dir.resolve()
    write_csv(output_dir / "headline_run_level.csv", run_rows)
    write_csv(output_dir / "headline_task_conservative.csv", task_rows)
    write_csv(output_dir / "external_public_patch_audit.csv", external_rows)
    write_csv(output_dir / "issue_contract_audit.csv", issue_rows)

    report = "\n\n".join(
        (
            "# Independently Reconstructed Headline Results",
            "## Run-level counts\n\n" + markdown_table(run_rows),
            "## Task-conservative counts\n\n" + markdown_table(task_rows),
            "## External public-patch audit\n\n" + markdown_table(external_rows),
            "## SWE-bench Lite issue-contract audit\n\n" + markdown_table(issue_rows),
        )
    )
    (output_dir / "headline_results.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    print(f"\nWrote reconstructed tables to {output_dir}")


if __name__ == "__main__":
    main()
