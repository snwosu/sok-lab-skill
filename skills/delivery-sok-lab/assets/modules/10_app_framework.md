## 8. App Framework test (C3 and M4)

The `appRepo` block in `c3-values.yaml` points the cluster manager at `apps/base/` in MinIO. Build and upload a tiny app that defines the `lab` index:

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
tar -C /tmp -czf /tmp/labapp.tgz labapp

kubectl -n minio port-forward svc/minio 9000:9000 &
# with the mc client on this host:
#   mc alias set lab http://127.0.0.1:9000 "$MINIO_USER" "$MINIO_PASS"
#   mc cp /tmp/labapp.tgz lab/apps/base/
```

Within about a minute (poll interval is 60 s):

```bash
kubectl -n $NS get clustermanager cm -o jsonpath='{.status.appContext}' | head -c 1500
kubectl -n $NS exec -it splunk-cm-cluster-manager-0 -- ls /opt/splunk/etc/manager-apps
```

App Framework is the only supported way to install apps, and it cannot delete apps once installed. For Enterprise Security or ITSI, see the Premium Apps page (ES needs manual packaging steps).
