#!/usr/bin/env bash
# Aplica los manifiestos declarativos en el clúster (vía SSH a control-plane).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/lib.sh"
cd "${ROOT}"

echo "==> Subir manifiestos a control-plane"
scp_control -r "${ROOT}/k8s" "vagrant@${CONTROL_IP}:/tmp/k8s"

echo "==> Aplicar manifiestos"
ssh_control 'bash -s' <<'EOF'
set -euo pipefail
export KUBECONFIG=/home/vagrant/.kube/config
K8S=/tmp/k8s
# Preparar hostPath del PV
sudo mkdir -p /data/fintech-sqlite
sudo chown -R 1000:1000 /data/fintech-sqlite

kubectl apply -f "${K8S}/00-namespace.yaml"
kubectl apply -f "${K8S}/01-configmap.yaml"
kubectl apply -f "${K8S}/02-secret.yaml"
kubectl apply -f "${K8S}/03-storage.yaml"
kubectl apply -f "${K8S}/04-rbac.yaml"
kubectl apply -f "${K8S}/05-backend.yaml"
kubectl apply -f "${K8S}/06-frontend.yaml"
kubectl apply -f "${K8S}/07-networkpolicy.yaml"

kubectl -n fintech rollout status deployment/backend --timeout=180s
kubectl -n fintech rollout status deployment/frontend --timeout=180s

kubectl -n fintech get all,pvc,networkpolicy,secret,configmap,sa
kubectl get nodes -o wide
echo
echo "Aplicación publicada en:"
echo "  Interfaz: http://192.168.56.30:30080"
echo "  API:      http://192.168.56.30:30050/api/health"
EOF
