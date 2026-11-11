## 1. Prepare the Kubernetes cluster (OpenShift)

`[UNVERIFIED]` Recalled, not run. There is no host to prepare and no K3s to install: skip the ufw, Transparent Huge Pages and K3s steps of the lab.

1. Log in and check the cluster:

```bash
oc login <API_URL>
oc get nodes
oc get sc
```

2. **Capacity:** the nodes' allocatable CPU and memory must cover the profile in section 0.
3. **Security context constraints:** OpenShift runs pods under SCCs, and the Splunk pods and the operator may need a specific one. Read the SOK docs for OpenShift and the cluster's policy before installing; this is the most likely first failure.
4. **Storage class:** note the default class and confirm it supports `ReadWriteOnce`.
5. **Access:** use `oc` where this runbook says `kubectl`, or point `kubectl` at the same cluster. A Route can replace the `port-forward` for the Splunk UI; this is a choice for the owner.
6. **Helm:** install Helm 3 and check `helm version`.

Checkpoint: nodes `Ready`, a default StorageClass present, the SCC question answered, `helm version` works.
