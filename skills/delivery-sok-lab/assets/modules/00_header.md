# SOK Lab Runbook: K3s + MinIO + Splunk Operator (S1, C3 and M4 via Helm)

Purpose: a throwaway lab so the delivery team has seen the Splunk Operator for Kubernetes (SOK) deploy the three Splunk Validated Architectures before a customer workshop.
Platform: **Linux only** (physical host, cloud VM or any Linux VM). Commands assume Ubuntu 22.04/24.04.

Source of truth: the SOK docs at https://splunk.github.io/splunk-operator/ (Helm Chart, Installing the Splunk Operator, SmartStore, App Framework, Multisite Examples, Splunk General Terms Migration pages), plus the `splunk/splunk-enterprise` chart's `values.yaml` and templates on GitHub.
Release used: **SOK 3.2.0** (change log dated 2026-09-08; supported Splunk Enterprise 10.6.0). Re-check the release page and change log before you start, since the docs move.

| Architecture | Chart switch | What the chart deploys |
|---|---|---|
| **S1** single server | `sva.s1.enabled=true` | Standalone |
| **C3** clustered + SHC, single site | `sva.c3.enabled=true` | ClusterManager, IndexerCluster(s), SearchHeadCluster(s) |
| **M4** clustered + SHC, multisite | `sva.m4.enabled=true` | ClusterManager (multisite), one IndexerCluster per site, SearchHeadCluster(s) |

Add `monitoringConsole.enabled=true` for a Monitoring Console in C3 and M4.
