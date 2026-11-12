## 11. Troubleshooting

```bash
kubectl -n splunk-operator logs deploy/splunk-operator-controller-manager --tail=100
kubectl -n $NS describe pod <pod>
kubectl -n $NS get events --sort-by=.lastTimestamp | tail -20
kubectl -n $NS exec -it <pod> -- tail -100 /opt/splunk/var/log/splunk/splunkd.log
```

| Symptom | Likely cause |
|---|---|
| CR phase `Error`, message `license not accepted` | `SPLUNK_GENERAL_TERMS` not set on the operator (section 3) |
| Helm error `no matches for kind "Standalone"` | CRDs not installed; apply them first (section 3) |
| Helm template error on C3/M4 | `indexerClusters` or `searchHeadClusters` list empty or missing `name` |
| Pods `Pending` | Not enough RAM/CPU, PVC not bound (`kubectl get pvc -A`), or a `zone` set that no node carries (M4) |
| `ImagePullBackOff` | Slow or rate-limited Docker Hub pull; pre-pull with `sudo k3s ctr images pull docker.io/splunk/splunk:<tag>` |
| Indexers wait forever | Cluster manager not `Ready`, or SmartStore endpoint/credentials wrong |
| Pods restart with `Startup probe failed`, exit code 137 | Limits too tight, so Splunk's first start outlasts the startup probe. Raise the limits (section 0 values), run `helm upgrade`, then `kubectl delete pod` the affected pods. Dependents (indexers, search heads, MC) restart once while the cluster manager is starting; that is expected |
| SmartStore errors in `splunkd.log` | Wrong endpoint, wrong secret key names (must be `s3_access_key` and `s3_secret_key`), or bucket missing |
| App never appears | Wrong `location` in the bucket or poll interval not elapsed |
