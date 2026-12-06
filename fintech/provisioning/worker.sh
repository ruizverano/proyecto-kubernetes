#!/usr/bin/env bash
# Une el worker al clúster usando el comando generado por el control-plane.
set -euo pipefail

JOIN_FILE=/vagrant/.kube-join.sh

echo "==> [worker] Esperando fichero de join (${JOIN_FILE})"
for i in $(seq 1 90); do
  if [[ -f "${JOIN_FILE}" ]] && grep -q 'kubeadm join' "${JOIN_FILE}"; then
    break
  fi
  sleep 5
done

if [[ ! -f "${JOIN_FILE}" ]]; then
  echo "ERROR: no aparece ${JOIN_FILE}. ¿Arrancó el control-plane?"
  exit 1
fi

if [[ -f /etc/kubernetes/kubelet.conf ]]; then
  echo "==> [worker] Ya unido al clúster, se omite join"
else
  echo "==> [worker] Ejecutando join"
  # shellcheck disable=SC1090
  bash "${JOIN_FILE}"
fi

echo "==> [worker] Worker listo ($(hostname))"
