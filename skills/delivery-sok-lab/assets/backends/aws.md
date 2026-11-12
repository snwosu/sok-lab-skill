## 2. Object store: Amazon S3

`[UNVERIFIED]` Everything in this section is recalled from the SOK docs and has not been run. Check each line against the SmartStore page for the release in use before relying on it.

MinIO is not deployed. SmartStore (and, for C3 and M4, the App Framework) uses a real S3 bucket.

1. **Create the bucket** in the same region as the cluster. Keep "block public access" on. Use a prefix per architecture, for example `smartstore/<arch>/`, and `apps/` for the App Framework.
2. **Permissions** the Splunk side needs on the bucket: list the bucket, and get, put and delete objects. Grant them through an IAM policy scoped to this bucket only.
3. **Endpoint:** the regional S3 endpoint, for example `https://s3.<region>.amazonaws.com` (`<ENDPOINT>` in the values files).
4. **Provider and storage type:** `<PROVIDER>` and `<STORAGE_TYPE>` in the values files. `aws` and `s3` are the expected values; confirm them in the SmartStore docs.
5. **Credentials:**
   - Static keys: create the `s3-secret` in section 4 from a dedicated IAM user's keys (`s3_access_key`, `s3_secret_key`). Never reuse another account's keys.
   - Identity: an IAM role bound to the pods (IRSA on EKS) or an instance profile. The `secretRef` lines are omitted in the values files; confirm in the docs that SmartStore accepts this.
6. **Check:** list the prefix with the AWS CLI (`aws s3 ls s3://<BUCKET>/smartstore/`) in place of the MinIO `mc` and `curl` commands in later sections.

Replace in the values files: `<ENDPOINT>`, `<PROVIDER>`, `<STORAGE_TYPE>`, `<BUCKET>`.

Teardown does not remove the bucket: empty and delete it yourself, and remove the IAM user or role.

Checkpoint: the AWS CLI lists the bucket with the Splunk credentials or role.
