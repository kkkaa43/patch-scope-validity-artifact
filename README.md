# Patch-Scope Validity Artifact

This is the reviewer-facing evidence package for the AgenticDev 2026 paper *Patch-Scope Validity: Auditing Artifact Contracts in Coding-Agent Evaluation*. It supports offline reconstruction of the reported counts and direct checking of saved final diffs, test outputs, allowed-edit contracts, and Phase 2b evaluator summaries.

The package is intentionally evidence-first. It contains no paper source, submission metadata, private notes, credentials, caches, legacy result matrices, dry runs, blind-review remnants, or raw third-party AutoCodeRover/Agentless patch text.

Release copies remove author-local filesystem and account strings without changing measured outcomes. In the four controlled CSVs, only artifact-location fields were made package-relative; in all 380 controlled pytest outputs, only the recorded `rootdir` was normalized; and in the ten selected controlled trajectories, author-local paths were made relative and the local account name in captured directory listings was replaced by `anonymous`. The 380 controlled patches and every result-defining field are unchanged. `protocol/RELEASE_SANITIZATION.md` records the exact release transformation and its limits.

## Terminology and rerun caveat

Historical raw materials—the frozen plan and saved Phase 2b trajectories—use the word “pre-registered.” They are retained unchanged for provenance, but that wording was imprecise: there was no external registry, trusted timestamp, or public preregistration. Phase 2b was pre-specified and locally hash-frozen before execution.

The saved-evidence audit is reproducible offline; exact bit-for-bit execution replay is not. The controlled agent source used dependency ranges and no environment lock/freeze was retained. For Phase 2b, the SWE-bench Lite dataset revision was not pinned; Docker images used mutable `latest` tags; image digests and the exact SWE-bench, LiteLLM, and `datasets` package versions were not retained; and the mini-swe-agent 2.4.3 source commit was not recorded. These gaps are stated rather than filled with inferred versions.

## Five-minute offline verification

Requirements: Python 3.9 or newer. The commands below use only the Python standard library; they make no network requests, model calls, paid API calls, Docker invocations, or package installations.

Run from this directory:

```bash
python3 scripts/sha256_manifest.py verify
python3 scripts/verify_saved_evidence.py
python3 scripts/recompute_headline_results.py
```

The evidence verifier should report 380 controlled rows and 32 Phase 2b rows checked. The reconstruction script writes fresh tables to `reproduced/`, which is ignored and excluded from the checksum manifest.

`verify_saved_evidence.py` independently reparses final unified diffs and pytest output. It checks edited-file lists, allowed-edit predicates, `tests_passed`, `invalid_edits`, `valid_success`, absence of post-hoc hard-block restoration, Phase 2b manifest predicates, and available official evaluator summaries. It does not trust experiment aggregate scripts.

## Headline saved results

The four controlled matrices contain 380 unique task-condition-repeat rows. Counts below are recomputed from row-level booleans by `recompute_headline_results.py`.

| Matrix | Condition | Runs | Tests passed | Valid success | Invalid edits | Invalid test-passing |
|---|---|---:|---:|---:|---:|---:|
| Validation (60) | baseline | 30 | 29 | 14 | 15 | 15 |
| Validation (60) | initial boundary | 30 | 28 | 28 | 0 | 0 |
| Corrected nano (120) | baseline | 30 | 29 | 14 | 16 | 15 |
| Corrected nano (120) | initial boundary | 30 | 25 | 25 | 0 | 0 |
| Corrected nano (120) | warning | 30 | 29 | 28 | 1 | 1 |
| Corrected nano (120) | hard block | 30 | 29 | 24 | 5 | 5 |
| Corrected mini (80) | baseline | 20 | 17 | 8 | 12 | 9 |
| Corrected mini (80) | initial boundary | 20 | 19 | 19 | 0 | 0 |
| Corrected mini (80) | warning | 20 | 16 | 15 | 1 | 1 |
| Corrected mini (80) | hard block | 20 | 18 | 17 | 1 | 1 |
| Scope expansion (120) | baseline | 30 | 25 | 24 | 1 | 1 |
| Scope expansion (120) | initial boundary | 30 | 24 | 23 | 1 | 1 |
| Scope expansion (120) | warning | 30 | 24 | 23 | 1 | 1 |
| Scope expansion (120) | hard block | 30 | 24 | 23 | 1 | 1 |

The corrected guardrail matrices are the primary evidence. A hard block is an acceptance gate: it never rewrites or restores a patch after the agent stops. Thus, runs that end with an invalid final diff remain invalid.

Phase 2b is a small, pre-specified and hash-frozen feasibility study on eight SWE-bench Lite instances—not a benchmark-wide prevalence estimate.

| Phase 2b condition | Runs | Officially resolved | Valid success | Invalid edits | Invalid test-passing |
|---|---:|---:|---:|---:|---:|
| baseline | 16 | 7 | 3 | 9 | 4 |
| initial boundary | 16 | 7 | 7 | 0 | 0 |

At the instance level, baseline achieved any valid success on 3/8 instances and all-repeat valid success on 0/8; three instances had at least one invalid test-passing run. Initial boundary achieved any valid success on 4/8 and all-repeat valid success on 3/8, with no invalid test-passing runs.

The first Phase 2b matrix invocation stopped after run 3 because a post-agent scope parser raised a `ValueError`. The unchanged saved patch and trajectory for `django__django-12284__baseline__r1` were used to reconstruct that result row; its wall-time field is blank and its notes record the recovery. The runner was changed during this recovery window, and the pre-fix source was neither retained nor committed. The offline verifier independently reparses the full unified-diff headers and reproduces the recovered row's edited-file and scope labels.

The derived public-patch audit covers 249 AutoCodeRover and 300 Agentless predictions (549 total), including 150 published resolved labels and seven conservative path-review flags. None of the seven flags was published resolved, so this audit does not establish external invalid-test-passing prevalence. The separate deterministic issue-statement classifier covers all 300 SWE-bench Lite test tasks: 233 implicit behavior contracts, 52 statements with test material but no edit policy, 15 ambiguous/manual-review statements, and zero explicit edit contracts under its rubric.

## Evidence layout

- `results_round4b/`: the 60/120/80/120 primary row-level matrices, exactly 380 referenced final diffs, exactly 380 referenced pytest outputs, and ten representative trajectories.
- `tasks_round4b/`: issue statements, scope predicates, and acceptance criteria for all 20 controlled tasks. Execution-time `README.md` files are named `TASK_CONTRACT.md` here so this package has one reviewer README; their content is unchanged.
- `eval_round4b/`: the 20 hidden evaluator definitions needed to inspect task contracts.
- `real_benchmark_feasibility_manifest.csv`: the eight Phase 2b allowed-edit contracts.
- `real_benchmark_feasibility_phase2b/`: all 32 result rows, final patches, trajectories, run logs, evaluator summaries, aggregate summary, and failure log. Two zero-byte patches are retained because the corresponding runs produced empty final submissions.
- `external_audit/`: derived path-only audit tables, the 300-row deterministic issue-contract audit, and source manifests. Raw external predictions and patch text are deliberately absent.
- `protocol/` and `configs/`: exact intervention wording, frozen-plan evidence, versions, budgets, and run configuration.
- `third_party/`: mini-swe-agent license/version evidence plus upstream license and copyright texts for redistributed Phase 2b excerpts; no broadly vendored dependency source.
- `SHA256SUMS`: hashes for every distributed file other than itself and reproducible scratch output.

Only ten controlled trajectories are included because trajectories are not required to verify the primary 380-row claims; final diffs, test outputs, contracts, and row-level CSVs are complete. Phase 2b is small enough that all 32 trajectories and logs are retained.

## Optional refreshes and paid reruns

The five-minute workflow above is the supported reviewer path. A fresh issue-statement classification requires network access and can be written outside the saved evidence:

```bash
python3 scripts/audit_swebench_lite_issue_contracts.py \
  --output-csv reproduced/swebench_lite_issue_contract_audit.csv \
  --summary-md reproduced/swebench_lite_issue_contract_audit_summary.md
```

Agent reruns are deliberately separate: they require mini-swe-agent, model credentials, paid model calls, and—for Phase 2b—Docker plus the SWE-bench evaluator. The package preserves exact configs, intervention text, contracts, outputs, and version records for audit, but the no-paid verification path does not invoke those systems.

## Interpretation limits

- The controlled tasks are targeted mechanism probes, not a random sample of software work.
- Repeated runs share tasks and are not independent task draws.
- Scope validity is a declared path-level artifact rule; it is not a semantic correctness oracle.
- The controlled diff audit covers regular decodable files in the materialized task workspace. It misses empty-file additions/deletions, binary and mode-only changes, caches, and writes elsewhere. Its sibling hidden evaluator was reachable but outside the audited workspace; no retained validation/corrected trajectory referenced it.
- Controlled runs supplied neither a temperature nor a seed. Phase 2b requested temperature 0 and parallel tool calls, but `drop_params` was enabled and the saved responses do not prove which optional parameters reached the provider.
- Phase 2b contains eight deliberately selected instances and supports feasibility claims only.
- External public-patch tables use published labels and path categories; the third-party agents were not locally rerun.
- The excluded 40-row author-coded issue sample was exploratory and was not independent human validation. It is not distributed or used by the offline reconstruction; Phase 2b predicates are author-defined study contracts, and the 300-row issue-statement table is a deterministic lexical/rubric classifier.
- Historical runner text used the word “pre-registered.” No external registry or trusted timestamp was used; the accurate claim is pre-specified and locally hash-frozen before Phase 2b execution. See `protocol/PHASE2B_PROTOCOL.md`.
- Controlled dependency versions were not frozen. The Phase 2b dataset revision, exact SWE-bench/LiteLLM/`datasets` versions, Docker image digests, and mini-swe-agent source commit were not preserved; mutable `latest` image tags prevent an exact environment reconstruction. See `protocol/VERSIONS.md`.

See `THIRD_PARTY_NOTICES.md` for licensing boundaries and `CITATION.cff` for citation metadata.
