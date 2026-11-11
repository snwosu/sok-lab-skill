## 4. Secrets and shared values

SmartStore and App Framework keys go in a Kubernetes secret (key names are fixed by the operator):

```bash
# default is S1; for C3 or M4 set NS=splunk-c3 or NS=splunk-m4 instead
NS=splunk-s1
kubectl create namespace $NS
kubectl -n $NS create secret generic s3-secret \
  --from-literal=s3_access_key="$MINIO_USER" \
  --from-literal=s3_secret_key="$MINIO_PASS"
```

> **Do not run the below command in step 4.** The secret does not exist until the operator has reconciled a Splunk custom resource in the namespace, which happens in section 5 (S1), 6 (C3) or 7 (M4). Running it now returns `NotFound`. Come back to this command once the `Standalone` (or `ClusterManager`) is `Ready`. For S1 the secret is named `splunk-splunk-s1-secret`, because the namespace is already called `splunk-s1`.

The operator creates a namespace-scoped secret named `splunk-<namespace>-secret` holding the generated admin password:

```bash
kubectl -n $NS get secret splunk-$NS-secret -o jsonpath='{.data.password}' | base64 -d; echo
```

Common SmartStore block (reused in each values file below). The chart passes `clusterManager.smartstore` and `standalone.smartstore` straight into the CR.

> **Reference only: do not run or apply this block in step 4.** It is a template (`<arch>` is a placeholder, so it is not valid as written). Each values file in sections 5, 6 and 7 already contains its own copy with the path filled in; for S1, use the block inside `s1-values.yaml` in section 5.

```yaml
smartstore:
  defaults:
    volumeName: ss-vol
  volumes:
    - name: ss-vol
      storageType: s3
      provider: minio
      path: smartstore/<arch>/
      endpoint: http://minio.minio.svc.cluster.local:9000
      secretRef: s3-secret
  indexes:
    - name: lab
      remotePath: $_index_name
      volumeName: ss-vol
```

Notes from the SmartStore page: SmartStore is configured only on Standalone and ClusterManager; the settings land in an app named `splunk-operator` (on the cluster manager under `manager-apps`, then the operator triggers a bundle push to peers); custom apps with higher precedence can overwrite it, so avoid conflicting SmartStore config in your own apps.
