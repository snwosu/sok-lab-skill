## 8. App Framework test (C3 and M4)

The `appRepo` block in `c3-values.yaml` points the cluster manager at `apps/base/` in MinIO. Build and upload a tiny app that defines a `labapp_idx` index. The steps are separate, so run them one at a time.

**Step 1: Create the app files**

```bash
mkdir -p /tmp/labapp/default
cat > /tmp/labapp/default/app.conf <<'EOF'
[install]
state = enabled
[package]
id = labapp
[ui]
is_visible = false
label = Lab app
EOF
cat > /tmp/labapp/default/indexes.conf <<'EOF'
[labapp_idx]
homePath   = $SPLUNK_DB/labapp_idx/db
coldPath   = $SPLUNK_DB/labapp_idx/colddb
thawedPath = $SPLUNK_DB/labapp_idx/thaweddb
repFactor  = auto
EOF
```

**Step 2: Package the app**

```bash
tar -C /tmp -czf /tmp/labapp.tgz labapp
tar -tzf /tmp/labapp.tgz
```

Expect `labapp/default/app.conf` and `labapp/default/indexes.conf` in the listing.

**Step 3: Open a path to MinIO**

```bash
kubectl -n minio port-forward svc/minio 9000:9000 >/dev/null 2>&1 &
sleep 2
```

Check that the path is open:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9000/minio/health/live
```

Expect `200`. A connection error means the port-forward is not running: check with `jobs`, then re-run the command above.

**Step 4: Upload the package to `apps/base/`**

This uses `curl` to sign the S3 request, so there is nothing to install. (MinIO no longer serves the `mc` binary from its download site, so do not use `mc` on the host.) If `$MINIO_USER` and `$MINIO_PASS` are not set, see the note in section 2.

```bash
curl -s -w "%{http_code}\n" -T /tmp/labapp.tgz \
  --user "$MINIO_USER:$MINIO_PASS" \
  --aws-sigv4 "aws:amz:us-east-1:s3" \
  -H "x-amz-content-sha256: UNSIGNED-PAYLOAD" \
  http://127.0.0.1:9000/apps/base/labapp.tgz
```

Expect `200`. Then confirm the file is in the bucket:

```bash
curl -s --user "$MINIO_USER:$MINIO_PASS" --aws-sigv4 "aws:amz:us-east-1:s3" \
  "http://127.0.0.1:9000/apps?list-type=2&prefix=base/" | grep -o "<Key>[^<]*</Key>"
```

Expect `<Key>base/labapp.tgz</Key>`.

When you are done, stop the port-forward with `kill %1`.

Within about a minute (poll interval is 60 s), run the checks below one at a time.

**Check 1: App Framework status on the cluster manager**

```bash
kubectl -n $NS get clustermanager cm -o jsonpath='{.status.appContext}' | head -c 1500
```

Look for these values in the JSON:

- `"appName":"labapp.tgz"` under `appSrcDeployStatus`, so the operator found the package.
- `"phase":"install"` with `"status":303`, and `"deployStatus":1`, meaning the app was installed on the cluster manager.
- `"bundlePushStage":3` and `"isDeploymentInProgress":false`, meaning the bundle push to the indexers has finished.

If the output is empty or `labapp.tgz` is missing, wait another minute and re-run it. If it is still missing, check the `appRepo` block in `c3-values.yaml` and that the file is in `apps/base/` (step 4).

**Check 2: The app is on the cluster manager**

```bash
kubectl -n $NS exec -it splunk-cm-cluster-manager-0 -- ls /opt/splunk/etc/manager-apps
```

Expect `labapp` in the listing, next to `_cluster` and `splunk-operator`.

**Check 3: The app reached the indexers**

```bash
kubectl -n $NS exec -it splunk-idx1-indexer-0 -- ls /opt/splunk/etc/peer-apps
```

Expect `labapp` here too. Repeat with `splunk-idx1-indexer-1` and `splunk-idx1-indexer-2` to confirm all three peers have it.

App Framework is the only supported way to install apps, and it cannot delete apps once installed. For Enterprise Security or ITSI, see the Premium Apps page (ES needs manual packaging steps).
