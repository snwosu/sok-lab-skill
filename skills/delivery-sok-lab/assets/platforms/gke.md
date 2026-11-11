## 1. Prepare the Kubernetes cluster (GKE)

`[UNVERIFIED]` Recalled, not run. There is no host to prepare and no K3s to install: skip the ufw, Transparent Huge Pages and K3s steps of the lab.

1. Connect to the cluster and check it:

```bash
gcloud container clusters get-credentials <CLUSTER> --region <REGION> --project <PROJECT>
kubectl get nodes
kubectl get sc
```

2. **Capacity:** the nodes' allocatable CPU and memory must cover the profile in section 0 (check `kubectl describe nodes`).
3. **Storage class:** note the default class (expected to be a persistent-disk class); Splunk PVCs use it unless a values file names another.
4. **Helm:** install Helm 3 and check `helm version`.
5. **Access to GCS:** with `smartstore = gcs` you can use a service-account key in a secret (section 4) or Workload Identity bound to the Splunk service account.

Checkpoint: nodes `Ready`, a default StorageClass present, `helm version` works.
