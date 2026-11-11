## 12. Teardown

The Helm page notes that `helm uninstall` does not clean up CRDs or PVCs by itself, so clean them manually.

```bash
helm uninstall splunk-c3 -n splunk-c3        # or splunk-s1 / splunk-m4
kubectl delete namespace splunk-c3           # removes leftover PVCs

# Full cleanup
helm -n splunk-operator uninstall splunk-operator
kubectl delete -f https://github.com/splunk/splunk-operator/releases/download/3.2.0/splunk-operator-crds.yaml
kubectl delete namespace minio splunk-operator

# Or remove K3s and all its data from the host
/usr/local/bin/k3s-uninstall.sh
```
