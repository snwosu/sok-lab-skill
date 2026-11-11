# SOK lab runbook: intake interview

Status: draft | Version: 0.1 | Reviewed: 2026-11-11 | Maintainer: delivery

Ask these with the question tool before generating. The tool allows 4 questions per round, 2 to 4 options each, plus a free-text "Other". Two rounds cover everything.

## Round 1

| Key | Question | Options | Used for |
|---|---|---|---|
| `environment` | Is this a non-production lab or a production setup? | `non-production`, `production` | production adds a DRAFT banner and the production readiness list |
| `customer` | Is this for a customer? | internal only (`null`), or a customer alias | customer adds a banner (alias, placeholders, "do not commit") |
| `platform` | Which Kubernetes platform? | `k3s` (single Linux host), `aks`, `eks`, `gke`; `openshift` or `other` through "Other" | replaces section 1 (host and K3s install) |
| `smartstore` | Which SmartStore backend? | `minio` (lab), `aws` (Amazon S3), `gcs`; `other` S3-compatible through "Other" | replaces section 2 and rewrites endpoint, provider and bucket paths |

## Round 2

| Key | Question | Options | Used for |
|---|---|---|---|
| `architecture` | Which architecture? | `s1`, `c3`, `m4` | selects section 5, 6 or 7; C3 and M4 add the App Framework test |
| `credentials` | How does Splunk authenticate to the object store? | `static` (keys in a secret), `identity` (IRSA, Workload Identity, instance profile) | `identity` drops the `secretRef` lines and flags the choice `[UNVERIFIED]` |

Ask `credentials` only when `smartstore` is not `minio`; MinIO always uses static keys.

## Follow-ups to ask in plain text, not as options

- Customer: which alias (`CUST-<letter>`), and where the output goes (customer folder under `artifacts/generated_files/`, then SharePoint).
- Cloud storage: the bucket name and region, only if the user has them; otherwise leave `<BUCKET>` and `<ENDPOINT>` as placeholders.
- Production: who is the owner, and who reviews the draft.

## Open topics

- Azure Blob as a SmartStore backend: whether 3.2.0 supports it is unconfirmed, so it is not an option yet. Owner: skill maintainer; closes when the SmartStore docs for the release in use are read.
