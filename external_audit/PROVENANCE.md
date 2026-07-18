# External Audit Provenance

This directory contains derived records only. Raw AutoCodeRover/Agentless prediction files, release archives, and patch text are intentionally excluded.

`external_patch_scope_audit.csv` contains 249 AutoCodeRover `acr-run-1` rows collected from the public run identified in `provenance/autocoderover_acr_run_1_source_manifest.json`. `agentless_patch_scope_audit.csv` contains 300 Agentless 1.5 GPT-4o rows identified in `provenance/agentless_1_5_gpt4o_source_manifest.json`. Each table retains source/run/instance keys, edited-file lists derived from public diffs, conservative path categories, and published resolution labels. It does not retain diff contents.

`multisource_external_audit_summary.csv` aggregates those 549 rows. `swebench_lite_issue_contract_audit.csv` is a deterministic rubric applied to all 300 public SWE-bench Lite issue statements; its implementation is `scripts/audit_swebench_lite_issue_contracts.py`.

An exploratory 40-row author-coded issue sample existed in the working directory but is deliberately excluded from this release. It was not independent human validation, is not an input to the offline reconstruction, and is not evidence for external invalid-test-passing prevalence. The Phase 2b manifest preserves author-defined study predicates and purposive selection rationales; those judgments are not benchmark-provided contracts.

These audits answer limited questions. Path categories identify files that warrant review; they do not prove that a test edit is invalid or that a source-only patch is correct. Published resolution labels were imported from the cited public result records and were not locally re-evaluated. The issue-statement classifier measures visible contract language, not agent behavior or invalid-edit prevalence.
