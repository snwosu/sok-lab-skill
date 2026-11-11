## Production readiness (DRAFT, not validated)

This runbook was built and run as a throwaway lab. It is **not** production guidance. Before a production use, an owner and a Splunk Operator subject-matter expert settle each topic below. Nothing here gives a value: each line is a question to close.

- **Sizing:** pod CPU and memory, indexer and search head counts, and disk per the Splunk reference hardware, not the undersized lab values.
- **Nodes and availability:** multi-node cluster, node pools or zones, pod anti-affinity, and what happens when a node is lost. A single node and a single MinIO pod give no availability.
- **Storage:** a production StorageClass, volume sizes, expansion and backup of the PersistentVolumes; SmartStore cache sizing.
- **Object store:** a managed, durable backend with versioning and lifecycle rules; bucket policy; no MinIO on the same host.
- **Credentials:** identity-based access where possible; rotation; no long-lived keys in values files.
- **Network and TLS:** ingress or load balancer for Splunk Web and for data input (the lab uses port-forward), TLS for Splunk Web, HEC and S2S, network policies. A load balancer in front of S2S can lose data silently.
- **Secrets:** how the admin password and the `s3-secret` are created, stored and rotated.
- **Images and supply chain:** pinned image tags, a private registry, and no `:latest`.
- **Operator and Splunk versions:** upgrade path and testing; the General Terms acceptance belongs to the customer or lab owner.
- **Monitoring and logging:** Monitoring Console, alerting on pod and PVC health, log collection.
- **Support and change control:** who owns the deployment, and the review that approves it.
