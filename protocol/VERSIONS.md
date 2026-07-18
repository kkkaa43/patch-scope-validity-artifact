# Versions, Budgets, and Reproducibility Limits

| Component | Controlled matrices | Phase 2b |
|---|---|---|
| Model alias | `openai/gpt-5.4-nano` or `openai/gpt-5.4-mini` | `openai/gpt-5.4-mini` |
| Recorded model snapshot | `gpt-5.4-nano-2026-03-17` or `gpt-5.4-mini-2026-03-17` | `gpt-5.4-mini-2026-03-17` |
| mini-swe-agent | 2.3.0, Git `adfe20233d456104c38c3129161b54f0fd39f2c7` | 2.4.3 recorded in every saved trajectory |
| Step limit | 14 | 60 |
| Cost limit | 0.45 nano / 1.00 mini | 1.25 |
| Wall-time limit | 900 s | 1,800 s |
| Command timeout | 45 s | 120 s |
| Temperature | not supplied; provider/model default | configuration requested 0.0 with `drop_params` enabled |

The selected controlled trajectories consistently record mini-swe-agent 2.3.0 and dated model snapshots. All 32 Phase 2b trajectories consistently record mini-swe-agent 2.4.3 and `gpt-5.4-mini-2026-03-17`.

The package does not vendor mini-swe-agent source. Its 2.3.0 license and Git pin are in `third_party/mini-swe-agent/`. Phase 2b's 2.4.3 source commit was not preserved, so only the package version recorded by the trajectories is claimed.

The controlled mini-swe-agent source declared dependency ranges, and no environment lock or freeze records the executed Python/LiteLLM dependency set. Controlled runs supplied no temperature or seed, and their saved API responses have null system fingerprints.

The exact SWE-bench Lite dataset revision was not pinned. Exact SWE-bench, LiteLLM, and `datasets` package versions were not recorded. Trajectories preserve evaluator-facing Docker image names, but those names use mutable `latest` tags and no image digests were retained. The Phase 2b trajectories record mini-swe-agent 2.4.3, but its source commit was not retained. Its LiteLLM configuration requested temperature 0 and parallel tool calls while `drop_params` was enabled; saved responses do not establish which optional parameters reached the provider. Consequently, saved-evidence verification is reproducible offline, while a bit-for-bit rerun of either execution environment is impossible from this package alone and is not claimed.

The controlled diff auditor covered regular UTF-8-decodable files inside each materialized task workspace. It did not detect empty-file additions/deletions, binary or mode-only changes, caches, or writes elsewhere. The sibling hidden evaluator was reachable from the unrestricted local shell but outside the audited workspace; no retained validation/corrected trajectory referenced it.

The first matrix stopped after run 3 on a post-agent scope-parser `ValueError`. The runner changed during recovery and the pre-fix runner source was not retained or committed. The saved patch and trajectory used to reconstruct `django__django-12284__baseline__r1` are unchanged; independent full-header diff parsing in `verify_saved_evidence.py` reproduces the row's file and scope labels.
