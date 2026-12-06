#!/usr/bin/env bash
# Levanta las dos VMs en secuencia (control-plane primero; el worker se une después).
# Necesario porque el synced_folder es rsync (unidireccional host→guest).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "${ROOT}"

export VAGRANT_DEFAULT_PROVIDER="${VAGRANT_DEFAULT_PROVIDER:-libvirt}"
VKM="/home/ruiz/Documentos/Maestria en DEVOPS UNIR/scripts/kvm-vagrant/vagrant-kvm"
if [[ -x "${VKM}" ]]; then
  VAGRANT_BIN=("${VKM}")
else
  VAGRANT_BIN=(vagrant)
fi

echo "==> Provider: ${VAGRANT_DEFAULT_PROVIDER}"
echo "==> 1/3  vagrant up control"
"${VAGRANT_BIN[@]}" up control --provider="${VAGRANT_DEFAULT_PROVIDER}" --no-parallel

echo "==> 2/3  Extraer comando de join al anfitrión"
"${VAGRANT_BIN[@]}" ssh control -c 'kubeadm token create --print-join-command' \
  | tr -d '\r' > "${ROOT}/.kube-join.sh"
chmod 755 "${ROOT}/.kube-join.sh"
grep -q 'kubeadm join' "${ROOT}/.kube-join.sh"
echo "    Join guardado en .kube-join.sh"

echo "==> 3/3  vagrant up worker (rsync incluye el join)"
"${VAGRANT_BIN[@]}" up worker --provider="${VAGRANT_DEFAULT_PROVIDER}" --no-parallel

echo
echo "==> Estado de las VMs"
"${VAGRANT_BIN[@]}" status

echo
echo "==> Nodos del clúster"
"${VAGRANT_BIN[@]}" ssh control -c 'kubectl get nodes -o wide'

echo
echo "Clúster listo."
echo "  control-plane: 192.168.56.30"
echo "  worker:        192.168.56.31"
