# Release sanitization record

This allowlisted reviewer package is not byte-for-byte identical to every author-local working-evidence file. Before release, local filesystem and account strings were normalized so the public package does not expose an author's home directory or account name.

The transformation is limited to:

- four controlled row-level CSVs: absolute workspace prefixes inside artifact-location fields were replaced by package-relative `results_round4b/...` paths;
- all 380 controlled pytest outputs: the recorded pytest `rootdir` was replaced by `/workspace/patch-scope-validity-artifact`;
- ten selected controlled trajectories: `config.output_path` and `environment.cwd` were made package-relative, other author-local workspace prefixes were removed where present, and the local account name in captured `ls` output was replaced by `anonymous`.

The 380 controlled final patch files are unchanged. The sanitization does not change task identifiers, conditions, repeats, model responses other than the listed location/account strings, edited-file sets, tests, pass/fail outcomes, scope labels, token/cost fields, guardrail events, or aggregate counts. Phase 2b result rows, patches, trajectories, evaluator outputs, and logs are distributed as retained except for the allowlist-based exclusion of unrelated working-directory material.

Because these substitutions change file bytes, `SHA256SUMS` authenticates the distributed, sanitized release copies. It is not presented as a hash of the author's private working directory. The offline verifier reparses the distributed patches and test outputs and checks every result-defining relation used by the paper.
