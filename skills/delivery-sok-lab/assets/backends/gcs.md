## 2. Object store: Google Cloud Storage (GCS)

`[UNVERIFIED]` Everything in this section is recalled from the SOK docs and has not been run. The provider values and the credential secret key name in particular must be read from the SmartStore page for the release in use.

MinIO is not deployed. SmartStore (and, for C3 and M4, the App Framework) uses a real GCS bucket.

1. **Create the bucket** in the cluster's region. Use a prefix per architecture, for example `smartstore/<arch>/`, and `apps/` for the App Framework.
2. **Permissions:** a dedicated service account with object read, write, list and delete on this bucket only.
3. **Endpoint:** `<ENDPOINT>` in the values files; the GCS API endpoint is expected to be `https://storage.googleapis.com`.
4. **Provider and storage type:** `<PROVIDER>` and `<STORAGE_TYPE>` in the values files. Confirm the exact values for GCS in the SmartStore docs.
5. **Credentials:**
   - Static: a service-account key stored in a Kubernetes secret in the Splunk namespace. The required secret key name differs from the S3 one; take it from the docs and do not paste the key into files or chat.
   - Identity: Workload Identity on GKE. The `secretRef` lines are omitted in the values files; confirm in the docs that SmartStore accepts this.
6. **Check:** list the prefix with `gcloud storage ls gs://<BUCKET>/smartstore/` in place of the MinIO `mc` and `curl` commands in later sections.

Replace in the values files: `<ENDPOINT>`, `<PROVIDER>`, `<STORAGE_TYPE>`, `<BUCKET>`.

Teardown does not remove the bucket: empty and delete it yourself, and remove the service account.

Checkpoint: `gcloud` lists the bucket with the Splunk service account.
