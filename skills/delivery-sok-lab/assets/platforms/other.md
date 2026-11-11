## 1. Prepare the Kubernetes cluster (other platform)

`[UNVERIFIED]` Generic checklist; nothing here was run on your platform. There is no host to prepare and no K3s to install: skip the ufw, Transparent Huge Pages and K3s steps of the lab.

1. Point `kubectl` at the cluster and check it:

```bash
kubectl config current-context
kubectl get nodes
kubectl get sc
```

2. **Capacity:** the nodes' allocatable CPU and memory must cover the profile in section 0.
3. **Storage class:** a default StorageClass that supports `ReadWriteOnce` and dynamic provisioning.
4. **Pod security:** check whether the platform enforces pod security or admission rules that block the Splunk or operator pods.
5. **Helm:** install Helm 3 and check `helm version`.

Checkpoint: nodes `Ready`, a default StorageClass present, `helm version` works.
