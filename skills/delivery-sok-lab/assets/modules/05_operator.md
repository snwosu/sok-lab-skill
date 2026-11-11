## 3. Install the CRDs and the Splunk Operator (Helm)

Per the Helm Chart page: the operator chart no longer carries the CRDs (too large for Helm's 1 MB limit), so install them first, server-side.

```bash
kubectl apply --server-side -f \
  https://github.com/splunk/splunk-operator/releases/download/3.2.0/splunk-operator-crds.yaml
kubectl get crd | grep enterprise.splunk.com
```

Add the chart repository and look at the values:

```bash
helm repo add splunk https://splunk.github.io/splunk-operator/
helm repo update
helm show values splunk/splunk-operator | less
helm show values splunk/splunk-enterprise > enterprise-values-default.yaml
```

### Splunk General Terms (required for operator 3.0.0 and later)

With Splunk Enterprise 10.x images, the operator needs `SPLUNK_GENERAL_TERMS=--accept-sgt-current-at-splunk-com`. The default is an empty string, and the custom resources then fail with `license not accepted`. Setting it means **you** have read and accepted the Splunk General Terms (https://www.splunk.com/en_us/legal/splunk-general-terms.html), so that acceptance is the lab owner's call. Do not set it on someone else's behalf.

Install the operator once, cluster-wide, as its own release (the enterprise charts below then use `splunk-operator.enabled=false`):

```bash
helm install splunk-operator splunk/splunk-operator \
  --namespace splunk-operator --create-namespace \
  --set splunkOperator.splunkGeneralTerms="--accept-sgt-current-at-splunk-com"

kubectl -n splunk-operator get pods
kubectl -n splunk-operator logs deploy/splunk-operator-controller-manager --tail=20
```

Checkpoint: operator pod `Running` with all containers ready (`1/1` on the 3.2.0 lab run; older releases showed `2/2` because of a kube-rbac-proxy sidecar), 0 restarts, and no errors in the logs.

Alternative from the docs: `kubectl apply --server-side -f` the `splunk-operator-cluster.yaml` release manifest (or `splunk-operator-namespace.yaml` for a single watched namespace) and edit `SPLUNK_GENERAL_TERMS` in the deployment. This runbook uses Helm.

The operator is preset to the Splunk Enterprise image listed in the release notes. To pin a specific one, set `RELATED_IMAGE_SPLUNK_ENTERPRISE` on the operator deployment, or `image.repository` in the enterprise chart values.
