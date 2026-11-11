## 1. Prepare the Linux host and install K3s

```bash
nproc; free -h; df -h /var/lib

# Ubuntu with ufw active: allow the K3s API and the pod/service networks (or disable ufw in a lab)
sudo ufw status
sudo ufw allow 6443/tcp
sudo ufw allow from 10.42.0.0/16 to any
sudo ufw allow from 10.43.0.0/16 to any

# Clock sync (TLS and clustering misbehave with drift)
timedatectl status | grep -i synchronized
```

The docs recommend disabling Transparent Huge Pages on Splunk nodes:

```bash
cat /sys/kernel/mm/transparent_hugepage/enabled
echo never | sudo tee /sys/kernel/mm/transparent_hugepage/enabled   # lab only, not persistent
```

Install K3s, kubectl access and Helm:

```bash
curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--disable traefik" sh -

mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $USER ~/.kube/config
export KUBECONFIG=~/.kube/config

kubectl get nodes
kubectl get sc            # expect "local-path (default)"

curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
helm version
```

Checkpoint: node `Ready`, a default StorageClass present.
