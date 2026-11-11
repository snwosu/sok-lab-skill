## 1. Prepare the Kubernetes cluster (AKS)

`[UNVERIFIED]` Recalled, not run. There is no host to prepare and no K3s to install: skip the ufw, Transparent Huge Pages and K3s steps of the lab.

1. Connect to the cluster and check it:

```bash
az aks get-credentials --resource-group <RESOURCE_GROUP> --name <CLUSTER>
kubectl get nodes
kubectl get sc
```

2. **Capacity:** the nodes' allocatable CPU and memory must cover the profile in section 0 (check `kubectl describe nodes`).
3. **Storage class:** note the default class (expected to be an Azure managed-disk class such as `managed-csi`); Splunk PVCs use it unless a values file names another. Confirm it supports `ReadWriteOnce`.
4. **Helm:** install Helm 3 on the machine you run `kubectl` from and check `helm version`.
5. **Access to the object store:** AKS does not provide S3 or GCS access. Use static keys in the `s3-secret` (section 4) unless you set up identity-based access to your chosen store.

Checkpoint: nodes `Ready`, a default StorageClass present, `helm version` works.
