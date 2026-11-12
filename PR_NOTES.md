# delivery-sok-lab: notes for the pull request

This folder mirrors the layout of the ecosystem repository, so `skills/delivery-sok-lab/` can be copied into its `skills/` directory as is.

## What changed
New skill `skills/delivery-sok-lab/` (status: draft, version 0.2.0). It interviews the user (non-production or production, customer or internal, Kubernetes platform, SmartStore backend, architecture, credential method) and assembles a Splunk Operator for Kubernetes runbook from modules. The baseline (non-production, K3s, MinIO, S1) is the runbook that was run on a real lab host with SOK 3.2.0.

## How it was checked
- `cd skills/delivery-sok-lab/tests && python3 -I -m unittest discover -p "test_*.py"`: 22 tests, all pass (every combination of environment, platform, backend and architecture assembles; branch-specific sections and placeholders; banners; input validation; no customer name in the modules).
- MEASURED: the baseline modules come from a runbook run on a single Ubuntu host (operator install, MinIO, S1 Standalone `Ready`, UI reached through an SSH tunnel). The C3 path was then run on the same host: C3 deployment, App Framework app push, ingestion and search, replication, Monitoring Console, SmartStore objects in MinIO, scale-out to 4 indexers and an indexer restart. The C3 modules now carry the fixes found in that run (higher pod limits, full path to `splunk` in `kubectl exec`, `show shcluster-status` on a search head, a `curl` upload in place of `mc`).
- NOT run: M4, AKS, EKS, GKE, OpenShift, AWS S3, GCS, identity-based credentials. These are marked `[UNVERIFIED]` in the assembled output and in `references/branching.md`.
- Still to run before the PR (repository checks): `python tools/lib/naming_lint.py` and `python tools/lib/push_guard.py check origin/main..HEAD`.

## Proposed `docs/development_log.md` entry
- New skill `delivery-sok-lab` v0.2.0 (draft): intake interview plus assembler for SOK runbooks. Baseline and C3 verified on a lab host; other branches unverified. Regression tests: `skills/delivery-sok-lab/tests/test_assemble.py`.

## Touches the criteria?
No activity catalogue, effort criteria, evidence grades or `CLAUDE.md` change. Linking the skill as a slash command touches `.claude/` (ecosystem lane), so a maintainer decides that.

## Open questions for the reviewer
- Is a Splunk Operator on Kubernetes lab runbook in scope for this repository, which is about cloud migrations? If not, where should it live?
- Naming: `delivery-sok-lab` fits the `<phase>-<category>` rule; is there a better category?
- Production variant: who is the Splunk Operator subject-matter reviewer?
- Azure Blob as a SmartStore backend: unconfirmed for the release in use, so not offered.
