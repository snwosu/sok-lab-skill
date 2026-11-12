---
name: delivery-sok-lab
description: Generate a Splunk Operator for Kubernetes (SOK) deployment runbook (S1 standalone, C3 or M4 via Helm) tailored to the situation. Asks first whether it is non-production or production, whether it is for a customer, which Kubernetes platform (K3s lab host, AKS, EKS, GKE, OpenShift) and which SmartStore backend (MinIO lab, AWS S3, GCS), then assembles the runbook. Use when the user asks for a SOK lab, a Splunk Operator runbook, a SmartStore on S3 or GCS setup for Kubernetes, or to adapt the SOK lab runbook for a customer.
mcp_dependencies:
  - filesystem-artifacts
version: 0.2.0
---

# SOK lab and deployment runbook

Status: draft. The baseline (non-production, K3s on one Linux host, MinIO, S1) and the C3 path on the same host are the runbook that was run on a real lab host. Every other branch is assembled from the same modules plus short variant notes that are **not yet validated**; the assembled output marks them `[UNVERIFIED]`.

## Workflow

1. **Interview before writing anything.** Ask the questions in `references/intake.md` with the question tool, in two rounds (it allows four questions per round). Do not skip a question because the answer looks obvious; do not guess an answer the user has not given.
2. **Write the answers** to `artifacts/scratchpad/sok_lab_answers.json` (gitignored), for example:
   `{"environment": "non-production", "customer": null, "platform": "k3s", "smartstore": "minio", "architecture": "s1", "credentials": "static"}`
   `customer` is `null` for an internal lab, or the alias `CUST-<letter>` for a customer (never the real name in a committed file).
3. **Assemble:** `.venv/bin/python skills/delivery-sok-lab/scripts/assemble_runbook.py --answers artifacts/scratchpad/sok_lab_answers.json --out "artifacts/generated_files/<customer folder>/[Draft] <Subject> - SOK runbook v0.1.md"`. The script prints the sections it omitted and the number of `minio` mentions left to fix by hand.
4. **Read the output** against `references/branching.md`. Resolve every `<PLACEHOLDER>` and every `[UNVERIFIED]` line with the user or the SOK docs for the release in use (the runbook names the release it was built on). Say which are still open.
5. **Hand over** the file with the open items listed. For a customer, the file lives in `artifacts/generated_files/` and the customer's SharePoint folder, never in the repository.

## Rules

- **Production is a draft.** The runbook is a lab. For `environment = production`, the output carries a DRAFT banner and the production readiness list (`assets/modules/production_draft.md`); do not present it as validated, and do not invent sizing, HA or security values. A Splunk Operator subject-matter expert reviews it first.
- **Splunk General Terms.** Setting `SPLUNK_GENERAL_TERMS` means the lab or customer owner accepts the Splunk General Terms. Never set it on their behalf; the runbook says so, and so do you.
- **Secrets.** Never print, paste or store `MINIO_PASS`, access keys, service-account JSON or tokens in files, chat or commands. The runbook reads them from Kubernetes secrets.
- **Customer data.** Real customer names, hosts, IPs, account ids and bucket names stay in local `artifacts/` and SharePoint. Committed text uses `CUST-<letter>` and placeholders. Run `python tools/lib/naming_lint.py` before committing.
- **Evidence labels.** A fact from a live run is MEASURED; something recalled from the docs and not checked is `[UNVERIFIED]`; something the owner chose is DECISION. Never mark a variant verified without saying how it was tested.
- **Human in the loop.** The runbook is a draft for the engineer who runs it.

## Files

| Path | Holds |
|---|---|
| `references/intake.md` | the interview questions, options and how each answer is used |
| `references/branching.md` | what each answer changes in the assembled runbook, and what is still unverified |
| `assets/modules/` | the baseline runbook split by section (numbering kept so cross-references hold) |
| `assets/platforms/` | replacements for section 1 on AKS, EKS, GKE, OpenShift and other clusters |
| `assets/backends/` | replacements for section 2 on AWS S3, GCS and other S3-compatible stores |
| `scripts/assemble_runbook.py` | assembles the runbook from the answers |
| `tests/` | checks that each answer produces the right sections |
