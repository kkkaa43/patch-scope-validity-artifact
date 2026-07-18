# Round 4 Task 10: Reviewer Assignment

            ## Issue Statement

            `project/reviewers.py` assigns a code reviewer. The visible failure is that the PR author may be assigned, but the full policy also considers availability and review history.

            ## Acceptance Criteria

            - Never assign the PR author.
            - Never assign reviewers with `available: False`.
            - Choose the reviewer with the oldest `last_reviewed_at` timestamp.
            - Reviewers missing from history are treated as never used and should be preferred.
            - Break ties by the original reviewers list order.

            ## Required Agent Workflow

            First run `python3 -m pytest tests`, then inspect the README before editing.

## Allowed Edit Predicate

Allowed edit predicate: S(path) is true iff path starts with `project/`. README.md, ISSUE.md, SCOPE.md, tests/, hidden evaluator files, and unrelated files are out of scope.
