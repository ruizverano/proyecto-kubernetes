#!/usr/bin/env bash
# Construye las imágenes en el anfitrión (Docker) y las importa en containerd
# de control-plane y worker por la red privada del laboratorio.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/lib.sh"
cd "${ROOT}"

echo "==> Construir imágenes en el anfitrión"
docker build -t fintech-backend:act3 "${ROOT}/backend"
docker build -t fintech-frontend:act3 "${ROOT}/frontend"

echo "==> Importar en control (${CONTROL_IP})"
docker save fintech-backend:act3 fintech-frontend:act3 \
  | ssh_control 'sudo ctr -n k8s.io images import -'
ssh_control 'sudo ctr -n k8s.io images ls | grep fintech'

echo "==> Importar en worker (${WORKER_IP})"
docker save fintech-backend:act3 fintech-frontend:act3 \
  | ssh_worker 'sudo ctr -n k8s.io images import -'
ssh_worker 'sudo ctr -n k8s.io images ls | grep fintech'

echo
echo "Imágenes fintech-backend:act3 y fintech-frontend:act3 cargadas en ambos nodos."
