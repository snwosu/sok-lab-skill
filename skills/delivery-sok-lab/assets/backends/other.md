## 2. Object store: other S3-compatible store

`[UNVERIFIED]` This section is generic. SmartStore through the custom resource supports S3 and S3-API-compliant stores, so any such store can replace MinIO, but nothing here was run.

MinIO is not deployed.

1. **Create the buckets** (or one bucket with prefixes) for SmartStore and, for C3 and M4, the App Framework.
2. **Endpoint:** the store's S3 API URL (`<ENDPOINT>` in the values files). Use HTTPS for anything that is not inside the cluster.
3. **Provider and storage type:** `<PROVIDER>` and `<STORAGE_TYPE>`. For an S3-compatible store the storage type is expected to be `s3`; the provider value comes from the SmartStore docs.
4. **Credentials:** an access key and secret key for a dedicated user with list, get, put and delete on the buckets, stored in the `s3-secret` (section 4; key names `s3_access_key` and `s3_secret_key`).
5. **Check:** list the buckets with that store's own CLI in place of the MinIO `mc` and `curl` commands in later sections.

Replace in the values files: `<ENDPOINT>`, `<PROVIDER>`, `<STORAGE_TYPE>`, `<BUCKET>`.

Checkpoint: the store's CLI lists the buckets with the Splunk credentials.
