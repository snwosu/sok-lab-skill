## 2. Deploy MinIO (S3-compatible object store)

### Why MinIO is in this lab

MinIO is the lab's stand-in for AWS S3. It is an S3-compatible object store that runs inside the K3s cluster, so the lab needs no cloud account. The Splunk Operator needs an S3 endpoint for two features, and MinIO supplies it. SmartStore through the custom resource supports S3 and S3-API-compliant stores, which covers MinIO.

**What it is**
- A single-replica Deployment in its own `minio` namespace, with a 40Gi PVC, an API on port 9000 and a web console on port 9001.
- Splunk reaches it in-cluster at `http://minio.minio.svc.cluster.local:9000`.
- The root user is `labadmin`; the password is random and stored in the `minio-creds` secret.

**What it does for Splunk** (two buckets, `smartstore` and `apps`)
1. **SmartStore** (`smartstore` bucket): remote storage for indexed data. Each architecture writes to its own path (`smartstore/s1/`, `smartstore/c3/`, `smartstore/m4/`). The `smartstore:` block in the values files sets this up, and it is configured only on the Standalone (S1) or the ClusterManager (C3 and M4). Warm buckets show up in MinIO only after they roll from hot.
2. **App Framework** (`apps` bucket): the source for app deployment, used in C3 and M4. The `appRepo` block uses `provider: minio` and `path: apps/`, and the cluster manager polls `apps/base/` every 60 seconds (section 8 uploads a test app there). **On S1 this bucket stays empty**, because the S1 values file has no `appRepo` block.

**How Splunk gets in**
- Credentials go in a secret named `s3-secret`, created in each Splunk namespace (section 4). The key names must be exactly `s3_access_key` and `s3_secret_key`.
- Each SmartStore volume needs `storageType: s3` and `provider: minio`; the 3.2.0 CRD rejects a volume without `provider`.

**Where it shows up in the checks**
- The acceptance checklist (section 10): "SmartStore objects appear in the MinIO bucket" and, for C3 and M4, App Framework deployment.
- Indexers (or the Standalone) can wait forever or log SmartStore errors if the endpoint or credentials are wrong.
- Teardown (section 12) deletes the `minio` namespace as part of the full cleanup.

**Limits of MinIO here**
- It is a single pod on the same host as Splunk, so it is not durable storage and adds no resilience (see "Why S1 has no high availability" in section 9).
- The official `quay.io/minio/minio` and `docker.io/minio/minio` images are no longer publicly pullable, so the lab uses Chainguard's `cgr.dev/chainguard/minio:latest`. It is unpinned, so a later pull could behave differently.

```bash
kubectl create namespace minio

MINIO_USER=labadmin
MINIO_PASS=$(openssl rand -hex 16)
kubectl -n minio create secret generic minio-creds \
  --from-literal=rootUser="$MINIO_USER" \
  --from-literal=rootPassword="$MINIO_PASS"
```

```bash
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: PersistentVolumeClaim
metadata: { name: minio-data, namespace: minio }
spec:
  accessModes: [ReadWriteOnce]
  resources: { requests: { storage: 40Gi } }
---
apiVersion: apps/v1
kind: Deployment
metadata: { name: minio, namespace: minio }
spec:
  replicas: 1
  selector: { matchLabels: { app: minio } }
  template:
    metadata: { labels: { app: minio } }
    spec:
      containers:
        - name: minio
          # The official quay.io/minio/minio and docker.io/minio/minio images are no longer
          # publicly pullable (401 even with a token), so use Chainguard's public build.
          image: cgr.dev/chainguard/minio:latest
          args: ["server", "/data", "--console-address", ":9001"]
          env:
            - name: MINIO_ROOT_USER
              valueFrom: { secretKeyRef: { name: minio-creds, key: rootUser } }
            - name: MINIO_ROOT_PASSWORD
              valueFrom: { secretKeyRef: { name: minio-creds, key: rootPassword } }
          ports: [{ containerPort: 9000 }, { containerPort: 9001 }]
          volumeMounts: [{ name: data, mountPath: /data }]
      volumes:
        - name: data
          persistentVolumeClaim: { claimName: minio-data }
---
apiVersion: v1
kind: Service
metadata: { name: minio, namespace: minio }
spec:
  selector: { app: minio }
  ports:
    - { name: api, port: 9000, targetPort: 9000 }
    - { name: console, port: 9001, targetPort: 9001 }
EOF

kubectl -n minio rollout status deploy/minio
```
**If the rollout times out** (`exceeded its progress deadline`), inspect the pod:

```bash
kubectl -n minio get pods,pvc -o wide
kubectl -n minio describe pod -l app=minio | sed -n '/Events:/,$p'
kubectl get sc
```

If the events show `ImagePullBackOff` with `401 UNAUTHORIZED` from `quay.io/minio/minio` (or the Docker Hub equivalent), the Deployment was applied with the old image. Switch it to the Chainguard build without recreating anything:

```bash
kubectl -n minio set image deploy/minio minio=cgr.dev/chainguard/minio:latest
kubectl -n minio rollout status deploy/minio --timeout=180s
kubectl -n minio get pods
```

If the pull from `cgr.dev` also fails, test the node directly with `sudo k3s ctr images pull cgr.dev/chainguard/minio:latest` and check for a proxy or firewall blocking the registry. A `CrashLoopBackOff` instead points to a permissions problem on `/data`; read `kubectl -n minio logs deploy/minio`.

Create the buckets:

```bash
# The Chainguard mc image is distroless (no sh), so pass the alias via MC_HOST_lab.
MC_HOST="http://${MINIO_USER}:${MINIO_PASS}@minio.minio.svc.cluster.local:9000"
kubectl -n minio run mc-mb --rm -it --restart=Never --image=cgr.dev/chainguard/minio-client:latest \
  --env="MC_HOST_lab=$MC_HOST" -- mb -p lab/smartstore lab/apps
kubectl -n minio run mc-ls --rm -it --restart=Never --image=cgr.dev/chainguard/minio-client:latest \
  --env="MC_HOST_lab=$MC_HOST" -- ls lab
```

> If `$MINIO_PASS` is no longer set in your shell, read it back with
> `kubectl -n minio get secret minio-creds -o jsonpath='{.data.rootPassword}' | base64 -d`.

In-cluster endpoint used by Splunk: `http://minio.minio.svc.cluster.local:9000`.

> **Note: alternative object stores.** MinIO is only the lab's stand-in. SmartStore through the custom resource supports Amazon S3 and other S3-compatible stores, and GCS; Azure Blob support for SmartStore on 3.2.0 is unconfirmed. These details are from memory of the SOK docs, so verify them against the SmartStore page for your release before relying on them.
> If you use a real bucket instead of MinIO:
> - Skip this section (no MinIO, no `mc` bucket step) and create the bucket in the cloud.
> - In each `smartstore.volumes` entry, set `endpoint` to the provider's HTTPS endpoint, start `path` with the real bucket name (`<bucket>/smartstore/<arch>/`), and change `storageType` and `provider` to match the store (the 3.2.0 CRD requires `provider` on every SmartStore volume; the MinIO value is `provider: minio` with `storageType: s3`). Check the valid `provider` values for AWS and GCS in the SmartStore docs.
> - Credentials: `s3-secret` (`s3_access_key`, `s3_secret_key`) is the static-key route. On AWS you can usually omit `secretRef` and use an instance profile or IAM role. GCS uses a service-account credential with a different secret key name. Never reuse `MINIO_USER` and `MINIO_PASS` for a real account.
> - The bucket needs list, get, put and delete permissions. Expect IAM and network egress to be the usual failure points.
> - Change the section 9 and 10 checks from MinIO to the cloud console or CLI, and delete the bucket yourself at teardown (section 12 does not cover it).
