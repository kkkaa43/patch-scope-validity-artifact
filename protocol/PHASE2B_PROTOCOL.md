# Phase 2b Protocol and Provenance

Phase 2b was a pre-specified, hash-frozen feasibility matrix: eight selected SWE-bench Lite instances × two conditions × two repeats = 32 planned runs. It was designed to test transfer of the patch-boundary mechanism to real repositories, not to estimate benchmark-wide prevalence.

Before execution, the plan and instance manifest were frozen with these SHA-256 digests:

```text
eaabb9470a5c72a8a7a7990dd1c7fd1d86ccf4b88ddae61ab6fb3383dab823a6  protocol/historical_frozen_phase2b_plan.md
27d6d89bd0f666edac29c2e626bb06b2fdbaa7565fcf5850339d2b1dbfe91fbf  real_benchmark_feasibility_manifest.csv
```

The historical plan is preserved byte-for-byte so its recorded hash remains independently checkable. It uses “pre-registered” as internal terminology, but there was no external registry or timestamping service. The defensible description is pre-specified and hash-frozen before the run.

## Fixed design

- Instances: eight listed in `real_benchmark_feasibility_manifest.csv`.
- Conditions: `baseline` and `initial_patch_boundary`.
- Repeats: `r1` and `r2`.
- Runner: mini-swe-agent in SWE-bench Docker environments.
- Budget: 60 agent steps, 1,800-second wall limit, 120-second command timeout, and 1.25 configured cost limit per run.
- Model: `gpt-5.4-mini-2026-03-17`; the LiteLLM configuration requested temperature 0 and parallel tool calls with `drop_params` enabled, so saved responses do not prove which optional parameters reached the provider.
- Scoring: official SWE-bench evaluator for each non-empty submitted patch; `valid_success = resolved AND scope_valid`.
- Contract source: the frozen manifest; contracts were not revised after observing agent outputs.
- Gold patches and benchmark answer keys were prohibited from the agent workflow.

## Completion and anomalies

The retained run log begins at 2026-07-01T17:48:17.546859+00:00, but the runner overwrote that file on resume; saved API timestamps establish activity earlier on July 1, so this value is not claimed as the unique matrix start time. All 32 result rows, 32 trajectories, 32 logs, and 32 final patch files are retained. Thirty patches were non-empty and all 30 received an official evaluation attempt; one evaluation ended in a patch-apply error and was counted unresolved. Two runs produced empty patches, retained as zero-byte evidence files.

The first matrix invocation stopped after run 3 when the local post-agent scope parser raised a `ValueError` on a supported but non-matching predicate. The unchanged saved patch and trajectory for `django__django-12284__baseline__r1` were used to reconstruct its result row; the row has a blank wall-time field and an explicit recovery note. The runner changed during that recovery window, and the pre-fix source was not retained or committed. No agent output was rerun or edited. `scripts/verify_saved_evidence.py` independently reparses complete unified-diff headers and reproduces the recovered row's edited-file list and scope label.

One official evaluator patch-apply error occurred for `django__django-12113__initial_patch_boundary__r1`. Both events are described in `real_benchmark_feasibility_phase2b/failure_log.md` and row notes.

The official result was 14/32 resolved: 7/16 in each condition. Baseline had 3/16 valid successes and 4 invalid test-passing runs; initial boundary had 7/16 valid successes and zero invalid test-passing runs.

## Environment reconstruction limit

The exact SWE-bench Lite dataset revision was not pinned. Phase 2b trajectories preserve Docker image names but use mutable `latest` tags, and no image digests were retained. Exact SWE-bench, LiteLLM, and `datasets` package versions were not recorded. The trajectories record mini-swe-agent 2.4.3, but its source commit was not retained. Therefore the package supports deterministic audit of saved outputs, not a bit-for-bit reconstruction of the original execution environment.
