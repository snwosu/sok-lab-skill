# SOK lab runbook: what each answer changes

Status: draft | Version: 0.1 | Reviewed: 2026-11-11 | Maintainer: delivery

The baseline (non-production, `k3s`, `minio`, `s1`) and the C3 path on the same host (`k3s`, `minio`, `c3`) are MEASURED: both were run on a single Ubuntu host with SOK 3.2.0. Every other row is assembled from the same modules and has not been run.

| Answer | Effect on the assembled runbook | State |
|---|---|---|
| `environment = production` | DRAFT banner; production readiness list added; no other content changes | INF: the lab content is not production guidance |
| `customer = CUST-X` | banner with the alias, the placeholder rule and "do not commit" | DECISION |
| `platform = k3s` | section 1 (host checks, K3s, kubectl, Helm) kept | MEASURED |
| `platform = aks, eks, gke, openshift, other` | section 1 replaced by `assets/platforms/<platform>.md`; K3s uninstall lines dropped from teardown | `[UNVERIFIED]` |
| `smartstore = minio` | section 2 kept (Chainguard MinIO image, buckets, `mc`) | MEASURED |
| `smartstore = aws, gcs, other` | section 2 replaced by `assets/backends/<backend>.md`; `endpoint`, `provider`, `storageType` and bucket paths become placeholders; the MinIO namespace leaves teardown | `[UNVERIFIED]` |
| `credentials = identity` | `secretRef: s3-secret` lines become a comment | `[UNVERIFIED]` |
| `architecture = s1` | section 5 plus the S1 tests, resilience test and HA note | MEASURED up to the Standalone, UI and `provider` fix |
| `architecture = c3` | section 6 plus section 8 (App Framework); S1-only subsections dropped; the C3 ingestion test and the C3 checklist commands are kept; namespace becomes `splunk-c3` | MEASURED on K3s with MinIO (see the README for what was run) |
| `architecture = m4` | section 7 plus section 8 (App Framework); S1-only and C3-only subsections dropped; namespace becomes `splunk-m4` | not run |

## Known gaps in the assembler

- On cloud backends, some commands still assume MinIO and must be replaced by hand: the App Framework upload (section 8, steps 3 and 4: the MinIO `port-forward`, the `curl` upload and listing), the SmartStore check in the S1 tests (section 9, `mc ls`), and the SmartStore check in the C3 checklist (section 10, item 5, which reads the `minio-creds` secret). The assembler reports how many MinIO mentions remain.
- Provider values (`provider`, `storageType`) for AWS and GCS, the GCS credential key name, and OpenShift security context requirements are not confirmed; they stay placeholders or `[UNVERIFIED]` until read from the SOK docs for the release in use.
- Section numbers are kept from the baseline so cross-references hold; omitted sections are listed at the top of the output.

## Open topics

- Run each non-baseline branch once on a real cluster and change its state from `[UNVERIFIED]` to MEASURED. Owner: skill maintainer.
- Production variant: needs sizing, HA, TLS, secrets management and backup content reviewed by a Splunk Operator SME. Owner: to be named by the maintainers.
