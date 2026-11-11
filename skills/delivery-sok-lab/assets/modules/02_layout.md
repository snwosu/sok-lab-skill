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

The docs' reference hardware (12 cores/12 GB per pod) is for production; the values below deliberately undersize pods for a lab.
