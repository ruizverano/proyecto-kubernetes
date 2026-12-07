#!/usr/bin/env bash
# Utilidades compartidas: Vagrant + SSH por la red privada 192.168.56.0/24.
# Tras instalar Calico, la red de gestión (192.168.121.0/24) puede dejar de
# responder; las IPs del laboratorio sí permanecen alcanzables.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export VAGRANT_DEFAULT_PROVIDER="${VAGRANT_DEFAULT_PROVIDER:-libvirt}"

CONTROL_IP="${CONTROL_IP:-192.168.56.30}"
WORKER_IP="${WORKER_IP:-192.168.56.31}"

VKM="/home/ruiz/Documentos/Maestria en DEVOPS UNIR/scripts/kvm-vagrant/vagrant-kvm"
if [[ -x "${VKM}" ]]; then
  VAGRANT_BIN=("${VKM}")
else
  VAGRANT_BIN=(vagrant)
fi

KEY_CONTROL="${ROOT}/.vagrant/machines/control/${VAGRANT_DEFAULT_PROVIDER}/private_key"
KEY_WORKER="${ROOT}/.vagrant/machines/worker/${VAGRANT_DEFAULT_PROVIDER}/private_key"
SSH_OPTS=(-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=15)

ssh_control() {
  ssh "${SSH_OPTS[@]}" -i "${KEY_CONTROL}" "vagrant@${CONTROL_IP}" "$@"
}

ssh_worker() {
  ssh "${SSH_OPTS[@]}" -i "${KEY_WORKER}" "vagrant@${WORKER_IP}" "$@"
}

scp_control() {
  scp "${SSH_OPTS[@]}" -i "${KEY_CONTROL}" "$@"
}
