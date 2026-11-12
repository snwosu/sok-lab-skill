# delivery-sok-lab

A Claude Code skill that generates a **Splunk Operator for Kubernetes (SOK)** runbook (S1 standalone, C3 or M4, installed with Helm) for the situation at hand. It interviews the user first, then assembles the runbook from modules.

Status: **draft, version 0.2.0.** The baseline path and the C3 path have been run on a real host. Everything else is marked `[UNVERIFIED]` in the generated output.

## What it asks

| Question | Options |
|---|---|
| Environment | non-production lab, production |
| Customer | internal only, or a customer alias (`CUST-<letter>`) |
| Kubernetes platform | K3s on one Linux host, AKS, EKS, GKE, OpenShift, other |
| SmartStore backend | MinIO (lab), AWS S3, GCS, other S3-compatible |
| Architecture | S1, C3, M4 |
| Object-store credentials | static keys, or identity (IRSA, Workload Identity, instance profile) |

The full interview is in [`skills/delivery-sok-lab/references/intake.md`](skills/delivery-sok-lab/references/intake.md). What each answer changes is in [`references/branching.md`](skills/delivery-sok-lab/references/branching.md).

## What is verified

| Branch | State |
|---|---|
| Non-production, K3s, MinIO, S1 | **Run on a lab host** with SOK 3.2.0: operator install, MinIO, S1 Standalone `Ready`, UI reached through an SSH tunnel |
| Non-production, K3s, MinIO, C3 | **Run on the same lab host** with SOK 3.2.0: cluster manager, 3 indexers, 3 search heads with an elected captain, deployer and Monitoring Console; App Framework app push; ingestion through an indexer and search through the search head cluster; replication; Monitoring Console overview; SmartStore objects in MinIO; scale-out to 4 indexers; one indexer pod restart (cluster status checked). Not confirmed: the app listing on every indexer and the search count after the restart |
| M4 | assembled from the same modules, **not run** |
| AKS, EKS, GKE, OpenShift | platform notes recalled from the docs, **not run** |
| AWS S3, GCS, other stores | backend notes recalled from the docs, **not run**; provider values and the GCS credential key name are placeholders |
| Production | a DRAFT banner and a list of questions to close; **no values**, and it needs review by a Splunk Operator subject-matter expert |

## Use it

Copy `skills/delivery-sok-lab/` into a Claude Code skills directory (for example `.claude/skills/` in a project, or `~/.claude/skills/`), then ask Claude for a SOK runbook. It runs the interview and the assembler for you.

To run the assembler directly:

```bash
cat > answers.json <<'EOF'
{"environment": "non-production", "customer": null, "platform": "k3s",
 "smartstore": "minio", "architecture": "s1", "credentials": "static"}
EOF
python3 skills/delivery-sok-lab/scripts/assemble_runbook.py --answers answers.json --out runbook.md
```

The script prints the sections it left out, the number of `minio` mentions still to fix by hand, any placeholders left (`<ENDPOINT>`, `<PROVIDER>`, `<STORAGE_TYPE>`, `<BUCKET>`) and the number of `[UNVERIFIED]` markers.

## Test it

```bash
cd skills/delivery-sok-lab/tests
python3 -I -m unittest discover -p "test_*.py"
```

The 20 tests check that every combination of environment, platform, backend and architecture assembles, that branch-specific sections and placeholders appear, that banners and input validation work, and that no customer name is in the modules.

## Layout

| Path | Holds |
|---|---|
| `skills/delivery-sok-lab/SKILL.md` | the workflow and the rules |
| `skills/delivery-sok-lab/references/` | the interview and the branching notes |
| `skills/delivery-sok-lab/assets/modules/` | the baseline runbook split by section (numbering kept so cross-references hold) |
| `skills/delivery-sok-lab/assets/platforms/` | replacements for the host and K3s section |
| `skills/delivery-sok-lab/assets/backends/` | replacements for the MinIO section |
| `skills/delivery-sok-lab/scripts/` | `assemble_runbook.py` |
| `skills/delivery-sok-lab/tests/` | unit tests |

## Rules that apply

- **Splunk General Terms:** setting `SPLUNK_GENERAL_TERMS` means the lab or customer owner accepts the terms. The skill never sets it for them.
- **Secrets:** never put passwords, keys or service-account JSON in files, chat or commands. The runbook reads them from Kubernetes secrets.
- **Customers:** generated runbooks for a customer stay in local folders and SharePoint, with the alias `CUST-<letter>`. Do not commit real customer names, hosts, IPs, account ids or bucket names.
- **Production:** treat the production variant as a draft until it has been reviewed.

## Known gaps

- On cloud backends, some commands still assume MinIO and must be replaced by hand: the App Framework upload (section 8, steps 3 and 4: the MinIO `port-forward`, the `curl` upload and listing), the SmartStore check in the S1 tests (section 9, `mc ls`), and the SmartStore check in the C3 checklist (section 10, item 5, which reads the `minio-creds` secret). The assembler reports how many MinIO mentions remain.
- Azure Blob as a SmartStore backend is not offered: support for the release in use is unconfirmed.
- Nothing beyond the S1 and C3 paths on K3s with MinIO has been run on a real cluster. HEC and S2S on C3 are optional and not run.
