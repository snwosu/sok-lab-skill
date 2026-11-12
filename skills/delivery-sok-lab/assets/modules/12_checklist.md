## 10. Acceptance checklist (mirrors the pilot success criteria)

- [ ] Operator pod `Running` with all containers ready (`1/1`); no `license not accepted` errors
- [ ] S1: Standalone `Ready`, `lab` index searchable (100 `lab:test` events from the `makeresults` test in section 9)
- [ ] C3: 3 peers with RF/SF met; SHC captain elected; MC lists all instances
- [ ] M4: peers visible in both sites; SHC connected to the multisite cluster
- [ ] SmartStore objects appear in the MinIO bucket
- [ ] App deployed through App Framework to all peers and SHC members
- [ ] HEC and S2S test events searchable
- [ ] Scale-out: `kubectl -n splunk-c3 patch indexercluster idx1 --type merge -p '{"spec":{"replicas":4}}'`
- [ ] Restart test: delete one indexer pod, it returns and no data is lost
- [ ] S1 restart test: delete `splunk-stdln-standalone-0`, it returns, the `Standalone` is `Ready` and the event count is unchanged (expect downtime during the restart; S1 has no HA, see section 9)
- [ ] M4: stop the pods of one site, searches still return data from the other

### How to check each C3 item

Set the variables first if you reconnected (`export KUBECONFIG=~/.kube/config`, `NS=splunk-c3`, and the `PW=...` line from section 9).

**1. Operator healthy, license accepted**

```bash
kubectl -n splunk-operator get pods
kubectl -n splunk-operator logs deploy/splunk-operator-controller-manager --tail=50 | grep -i license
```

Expect the pod `1/1 Running` and no `license not accepted` lines.

**2. C3 peers, SHC captain, all pods ready**

```bash
kubectl -n $NS get pods
kubectl -n $NS exec -it splunk-cm-cluster-manager-0 -- /opt/splunk/bin/splunk show cluster-status -auth admin:$PW
kubectl -n $NS exec -it splunk-shc1-search-head-0 -- /opt/splunk/bin/splunk show shcluster-status -auth admin:$PW
```

Expect all pods `1/1`, replication and search factor met, and a captain elected with 3 members `Up`.

**3. Monitoring Console lists all instances**

```bash
kubectl -n $NS port-forward svc/splunk-mc-monitoring-console-service 8001:8000 >/dev/null 2>&1 &
sleep 2
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8001/
```

Use local port 8001 here. Port 8000 is taken if the search head forward from section 9 is still running (check with `jobs`). Expect `200` or `303` from the `curl`. If you connect over SSH, open a tunnel for this port too: `ssh -L 8001:127.0.0.1:8001 <your-ssh-login>`. Browse to `http://127.0.0.1:8001` and log in as `admin`. The console opens on **Overview** (path `/app/splunk_monitoring_console/monitoringconsole_overview`). Stop the port-forward afterwards with `kill %1`.

What to expect on that page:

- **Mode: Distributed**, so the console has discovered the other instances on its own.
- **Indexers:** the number you deployed, each on its own machine.
- **Cluster Manager:** 1, with its status showing the peers searchable and the bucket copies.
- **Search Heads:** at least the 3 members. The count can be higher, because the console may also list other search-capable instances such as the deployer or itself.
- **License Managers:** each instance can be its own license manager when no separate license manager is set up.
- Indexing rate, concurrent searches and the resource boxes may show N/A for the first few minutes, until the console has collected data. They do not affect this check.

For the instance list in detail, open **Settings > General Setup**: the cluster manager, 3 indexers and 3 search heads should be listed.

**4. App on all peers and SHC members**

```bash
for i in 0 1 2; do kubectl -n $NS exec splunk-idx1-indexer-$i -- ls /opt/splunk/etc/peer-apps | grep labapp; done
```

Expect `labapp` three times. Section 8 pushes the app to the cluster (indexers); App Framework sends cluster-scoped apps to the search head cluster through the deployer only when the `appRepo` block is set on the `searchHeadCluster`, so do not expect it on the search heads in this lab.

**5. SmartStore objects in MinIO**

New events sit in a hot bucket until it rolls to warm, so force a roll first. This command is not tested in this lab; if it errors, wait for the natural roll instead.

```bash
kubectl -n $NS exec splunk-idx1-indexer-0 -- /opt/splunk/bin/splunk _internal call /data/indexes/lab/roll-hot-buckets -method POST -auth admin:$PW
```

Then list the bucket. Start the MinIO port-forward as in section 8 step 3, and set the credentials again if you reconnected (an `InvalidAccessKeyId` or `HTTP 403` means they are empty):

```bash
MINIO_USER=$(kubectl -n minio get secret minio-creds -o jsonpath='{.data.rootUser}' | base64 -d)
MINIO_PASS=$(kubectl -n minio get secret minio-creds -o jsonpath='{.data.rootPassword}' | base64 -d)
```

Then:

```bash
curl -s --user "$MINIO_USER:$MINIO_PASS" --aws-sigv4 "aws:amz:us-east-1:s3" \
  "http://127.0.0.1:9000/smartstore?list-type=2&prefix=c3/" | grep -o "<Key>[^<]*</Key>" | head
```

If this prints nothing, run it again without the `grep` to see the raw response and HTTP code. No keys with `HTTP 200` means no bucket has rolled to warm yet.

Expect keys under `c3/lab/`. The index path in the values file is `smartstore/c3/`, which MinIO maps to bucket `smartstore` and prefix `c3/`.

**6. HEC and S2S**

These are optional for C3 (section 9). Tick them only if you configured them.

**7. Scale-out of indexers**

Use Helm so the change is not undone by the next upgrade (the `kubectl patch` form in the checklist is overwritten by `helm upgrade`):

```bash
helm upgrade splunk-c3 splunk/splunk-enterprise -n $NS -f c3-values.yaml --set indexerCluster.replicaCount=4
kubectl -n $NS get pods -w
```

Expect `splunk-idx1-indexer-3` to appear and reach `1/1`. Then:

```bash
kubectl -n $NS exec -it splunk-cm-cluster-manager-0 -- /opt/splunk/bin/splunk show cluster-status -auth admin:$PW
```

Expect 4 peers, all `Up` and `Searchable YES`, with replication and search factor met and all data searchable. The new indexer needs a few minutes to reach `1/1`, and the node must have room for it.

The new peer has a much lower bucket count than the others. That is expected: a new peer only receives new buckets, and existing buckets are not moved to it automatically. To move data on purpose, run `splunk rebalance cluster-data -action start` on the cluster manager; this is optional, adds load, and has not been run.

**8. Restart test (one indexer)**

Record the count first, in the search head UI: `index=lab | stats count` (expect 100).

```bash
kubectl -n $NS delete pod splunk-idx1-indexer-1
kubectl -n $NS get pods -w
```

Wait for the pod to return `1/1` (several minutes), then:

```bash
kubectl -n $NS exec -it splunk-cm-cluster-manager-0 -- /opt/splunk/bin/splunk show cluster-status -auth admin:$PW
```

Pass criteria: the same pod name returns, the peer is `Up` again, replication and search factor are met, and the search still returns 100. While the pod is down the search should keep working, because the other peers hold copies.
