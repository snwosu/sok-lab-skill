## 1. Prepare the Kubernetes cluster (EKS)

`[UNVERIFIED]` Recalled, not run. There is no host to prepare and no K3s to install: skip the ufw, Transparent Huge Pages and K3s steps of the lab.

1. Connect to the cluster and check it:

```bash
aws eks update-kubeconfig --region <REGION> --name <CLUSTER>
kubectl get nodes
kubectl get sc
```

2. **Capacity:** the nodes' allocatable CPU and memory must cover the profile in section 0 (check `kubectl describe nodes`).
3. **Storage:** PersistentVolumeClaims on EKS need the EBS CSI driver add-on on current Kubernetes versions; confirm it is installed. Note the default StorageClass and, if you want a different volume type, create or name one in the values files.
4. **Helm:** install Helm 3 and check `helm version`.
5. **Access to S3:** with `smartstore = aws` you can use static keys in the `s3-secret` (section 4) or an IAM role bound to the Splunk service account (IRSA).

Checkpoint: nodes `Ready`, a default StorageClass present, a test PVC binds, `helm version` works.
