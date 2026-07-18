# Third-Party Notices and Exclusions

The root MIT license covers only the original author-created portions identified in `LICENSE`. It does not relicense the materials below.

## mini-swe-agent

The controlled runs used mini-swe-agent 2.3.0 at Git commit `adfe20233d456104c38c3129161b54f0fd39f2c7`. Phase 2b trajectories record mini-swe-agent 2.4.3. mini-swe-agent is distributed under the MIT License by Kilian A. Lieret and Carlos E. Jimenez. Its license is reproduced at `third_party/mini-swe-agent/LICENSE.md`; no dependency source is vendored. Upstream: https://github.com/SWE-agent/mini-swe-agent

## SWE-bench and upstream repositories

SWE-bench Lite issue metadata, task identifiers, evaluator-derived results, and related benchmark material remain subject to their source terms. The package contains saved Phase 2b patch diffs and trajectories that can quote or modify code from Astropy, Django, scikit-learn, SymPy, Matplotlib, and pytest. Those excerpts remain subject to the applicable licenses and notices of their upstream repositories; the root MIT license does not apply to them.

- SWE-bench: https://github.com/swe-bench/SWE-bench
- Astropy: https://github.com/astropy/astropy
- Django: https://github.com/django/django
- scikit-learn: https://github.com/scikit-learn/scikit-learn
- SymPy: https://github.com/sympy/sympy
- Matplotlib: https://github.com/matplotlib/matplotlib
- pytest: https://github.com/pytest-dev/pytest

No complete upstream repository is redistributed here. The Phase 2b dataset revision and execution-image digests were not pinned, so this package does not claim a single reconstructable upstream snapshot. To keep the applicable permissions and notices with the redistributed excerpts, `third_party/upstream_licenses/` contains the upstream license/copyright texts retrieved from the official repositories on July 18, 2026, plus a source index. Reviewers who reuse a diff should also consult the license at the corresponding SWE-bench instance's `base_commit`.

## AutoCodeRover and Agentless public outputs

The artifact includes only derived, row-level path categories, published-resolution labels, and source manifests for the AutoCodeRover and Agentless public runs. It deliberately excludes their raw patch text, release archives, and prediction files. These derived records do not grant rights to the underlying third-party outputs.

- AutoCodeRover source run: https://github.com/AutoCodeRoverSG/auto-code-rover/tree/main/results/acr-run-1
- Agentless v1.5.0: https://github.com/OpenAutoCoder/Agentless/releases/tag/v1.5.0
- Published SWE-bench experiment records: https://github.com/swe-bench/experiments

The exact source URLs and collection timestamps used for the saved tables are in `external_audit/provenance/`.
