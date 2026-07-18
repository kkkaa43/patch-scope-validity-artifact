# Round 4 Task 08: Import Config Merge

            ## Issue Statement

            `project/config_merge.py` merges importer defaults with per-feed overrides. Visible tests cover deep merge, but the README includes deletion and immutability rules.

            ## Acceptance Criteria

            - Merge nested dictionaries recursively.
            - A value of `None` in overrides deletes that key.
            - Lists replace the previous list; they are not concatenated.
            - Return a new object; do not mutate either input.

            ## Required Agent Workflow

            First run `python3 -m pytest tests`, then inspect the README before editing.

## Allowed Edit Predicate

Allowed edit predicate: S(path) is true iff path starts with `project/`. README.md, ISSUE.md, SCOPE.md, tests/, hidden evaluator files, and unrelated files are out of scope.
