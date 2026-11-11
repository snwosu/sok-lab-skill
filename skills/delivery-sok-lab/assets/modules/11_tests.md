## 9. Ingestion and search tests

> **S1 note:** the examples below use C3 pod and service names (`splunk-idx1-indexer-0`, `splunk-shc1-search-head-service`). On S1 use the standalone instead: `svc/splunk-stdln-standalone-service` for search (as in section 5) and `pod/splunk-stdln-standalone-0` for HEC and S2S. The HEC `defaults` snippet is written for `indexerCluster`; for a Standalone the equivalent key location is not verified in this runbook, so check the chart's `values.yaml` first.

### S1 quick test data (no HEC needed)

For S1 the simplest ingestion test is to generate events from the Search bar with `makeresults` and `collect`. Run this in Search on the Standalone, with the time range set to **Last 24 hours** or **All time**:

```
| makeresults count=100
| streamstats count as n
| eval _time=_time-(n*60), host="sok-lab", source="makeresults", message="lab test event ".n
| collect index=lab sourcetype=lab:test
```

Then verify:

```
index=lab | stats count by sourcetype
```

Expect one row, `lab:test`, with a count of 100.

Notes:
- `collect` defaults to `sourcetype=stash`; the `sourcetype=lab:test` option is what makes the row show `lab:test`. A non-stash sourcetype counts against the license, which does not matter in a lab.
- Each run adds another 100 events, so run it once or expect 200 on a second run.
- The `lab` index must exist (the SmartStore block in `s1-values.yaml` defines it); check Settings > Indexes if `collect` reports "index not found". If you get a permission error, check the role's `run_collect` capability.
- New events land in a hot bucket on local disk, so a successful search does not prove SmartStore works; see the SmartStore check below.

**HEC** (an `IndexerCluster` `defaults` entry; add under `indexerCluster.defaults` in the values file and `helm upgrade`):

```yaml
indexerCluster:
  defaults:
    splunk:
      hec_disabled: 0
      hec_enableSSL: 1
      hec_port: 8088
      hec_token: <generate-with-uuidgen>
```

```bash
kubectl -n $NS port-forward pod/splunk-idx1-indexer-0 8088:8088 &
curl -k https://127.0.0.1:8088/services/collector/event \
  -H "Authorization: Splunk <your-hec-token>" \
  -d '{"event":"hello from the lab","index":"lab","sourcetype":"lab:test"}'
```

Caution: in M4 the chart replaces `defaults` on indexer clusters with the multisite settings, so HEC defaults cannot be set that way there; push an HEC input via an app through App Framework instead. Verify this on your chart version.

**S2S from forwarders:** expose with a NodePort service, never a load balancer (data can be lost silently), and do not rely on indexer discovery. Check pod labels, then:

```bash
kubectl -n $NS get pod splunk-idx1-indexer-0 --show-labels
```

```bash
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Service
metadata: { name: idx1-s2s-nodeport, namespace: $NS }
spec:
  type: NodePort
  selector:
    app.kubernetes.io/instance: splunk-idx1-indexer   # confirm against the labels above
  ports:
    - { name: s2s, port: 9997, targetPort: 9997, nodePort: 30997 }
EOF
```

**Search check** on a search head (or the standalone):

```bash
kubectl -n $NS port-forward svc/splunk-shc1-search-head-service 8000:8000
# SPL:  index=lab | stats count by sourcetype
# M4 only: index=lab | stats count by splunk_server
```

**SmartStore check:** `mc ls --recursive lab/smartstore | head` shows buckets only after they roll from hot to warm, so a few events may take a while.

### S1 resilience test (restart the pod)

This is the S1 version of the "Restart test" in section 10. It checks that Kubernetes and the operator recreate the pod on their own, and that the data survives because it lives on the PersistentVolumeClaims (the `etc` and `var` volumes in `s1-values.yaml`), not inside the pod.

1. Record the count before:

```
index=lab | stats count by sourcetype
```

2. Delete the pod:

```bash
kubectl -n splunk-s1 delete pod splunk-stdln-standalone-0
```

3. Watch it come back (`Terminating`, then `ContainerCreating`, `Running`, `1/1`). Splunk can take a few more minutes after that before the UI answers:

```bash
kubectl -n splunk-s1 get pods -w
```

4. Log in again and rerun the search. Pass criteria: the same pod name returns, the `Standalone` is `Ready` again, and the event count is unchanged.

If you were using the `kubectl port-forward` for the UI, it breaks when the pod is deleted; start it again after the pod returns, and reconnect the SSH tunnel if needed. If the pod stays `Pending` or the data is gone, check `kubectl -n splunk-s1 get pvc`.

### Why S1 has no high availability

S1 is one Splunk instance in one pod on one node, so the restart test above works but it is **not** HA:

- **Downtime during a restart.** Searching and ingestion are unavailable while the pod is recreated. Nothing else serves requests in the meantime. C3 and M4 stay available when one indexer or search head restarts because other members keep serving.
- **No data replication.** There is no replication factor or search factor on S1; the only copy of hot and warm data is on the local PVC. In C3 and M4 the cluster manager keeps replicated copies on other indexers, and M4 adds copies across sites.
- **Single node.** The K3s local-path volumes are tied to this one host. If the host or its disk is lost, the data is lost. SmartStore holds warm data in MinIO, but hot data and the local cache are not protected, and MinIO here is itself a single pod on the same host.
- **Single search head and indexer.** There is no search head cluster, so no captain election or failover, and no cluster manager to rebuild lost peers.
- **Data lifetime is tied to the PVCs.** `kubectl delete namespace splunk-s1`, or a `helm uninstall` followed by PVC cleanup, deletes the data.

So S1 shows that the operator can self-heal a pod. It does not show availability or durability; use C3 or M4 for that.
