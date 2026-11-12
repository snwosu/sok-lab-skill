## 0. Lab layout and sizing

```
Linux host "sok-lab" (Ubuntu, x86_64 or arm64)
  └─ K3s (single node, local-path StorageClass)
       ├─ ns minio            MinIO (SmartStore + App Framework buckets)
       ├─ ns splunk-operator  SOK operator 3.2.0 (Helm, cluster-wide)
       └─ ns splunk-s1 | splunk-c3 | splunk-m4   one architecture per namespace
```

Run **one architecture at a time** on a single host and tear it down before the next (section 11).

| Profile | vCPU | RAM | Disk | Fits |
|---|---|---|---|---|
| S1 only | 4 | 12 GB | 60 GB | MinIO + S1 |
| C3 or M4 | 8 | 32 GB | 120 GB | MinIO + CM + indexers + SHC (3 members + deployer) + MC, with the trimmed pod resources in the values files below |

The docs' reference hardware (12 cores/12 GB per pod) is for production. The lab deliberately undersizes the pods through the `resources:` blocks in the values files: `s1-values.yaml` in section 5, `c3-values.yaml` in section 6 and `m4-values.yaml` in section 7.

| Pod | Requests | Limits |
|---|---|---|
| S1 standalone | 500m CPU, 2 GiB | 2 CPU, 4 GiB |
| Cluster manager (C3, M4) | 500m CPU, 2 GiB | 2 CPU, 4 GiB |
| Indexers and search heads (C3, M4) | 500m CPU, 2 GiB | 4 CPU, 6 GiB |

These limits are the values proven on an 8 CPU, 32 GB VM. Smaller limits (cluster manager 1 CPU and 2 GiB, indexers and search heads 2 CPU and 4 GiB) caused startup-probe kills in testing.

The Monitoring Console and the search head cluster deployer have no `resources:` block in the values files, so they run with the operator's defaults. Do not use these lab values for sizing.
