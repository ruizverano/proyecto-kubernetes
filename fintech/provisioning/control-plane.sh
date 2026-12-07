#!/usr/bin/env bash
# Inicializa el control-plane, instala CNI Calico (soporta NetworkPolicy) y deja el join listo.
set -euo pipefail

CONTROL_IP="${1:?IP del control-plane requerida}"
POD_CIDR="${2:-192.168.0.0/16}"

if [[ -f /etc/kubernetes/admin.conf ]]; then
  echo "==> [control] Clúster ya inicializado, se omite kubeadm init"
else
  echo "==> [control] kubeadm init en ${CONTROL_IP}"
  kubeadm init \
    --apiserver-advertise-address="${CONTROL_IP}" \
    --pod-network-cidr="${POD_CIDR}" \
    --node-name=fintech-control
fi

echo "==> [control] kubeconfig para root, vagrant y /vagrant"
mkdir -p /home/vagrant/.kube /vagrant/.kube
cp -f /etc/kubernetes/admin.conf /home/vagrant/.kube/config
cp -f /etc/kubernetes/admin.conf /vagrant/.kube/config
chown -R vagrant:vagrant /home/vagrant/.kube
chmod 600 /home/vagrant/.kube/config /vagrant/.kube/config
export KUBECONFIG=/etc/kubernetes/admin.conf

echo "==> [control] Red de pods (Calico — NetworkPolicy)"
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/calico.yaml
# Forzar que Calico use la red privada del laboratorio (192.168.56.0/24) y no la NAT,
# que en VirtualBox tiene la misma IP (10.0.2.15) en ambos nodos.
kubectl -n kube-system set env daemonset/calico-node IP_AUTODETECTION_METHOD="cidr=${CONTROL_IP%.*}.0/24"

# Permitir programar pods también en el control-plane (laboratorio de 2 nodos)
kubectl taint nodes fintech-control node-role.kubernetes.io/control-plane- 2>/dev/null || true

echo "==> [control] Generar comando de join para el worker"
# Se guarda en el guest; el script del anfitrión lo recupera por SSH
# (rsync es unidireccional host→guest y no comparte escrituras entre VMs).
kubeadm token create --print-join-command | tee /root/kube-join.sh /home/vagrant/kube-join.sh >/dev/null
chmod 755 /root/kube-join.sh /home/vagrant/kube-join.sh
chown vagrant:vagrant /home/vagrant/kube-join.sh

echo "==> [control] Esperando que el nodo control esté Ready"
for i in $(seq 1 90); do
  if kubectl get node fintech-control 2>/dev/null | grep -q ' Ready'; then
    break
  fi
  sleep 5
done

kubectl get nodes -o wide || true
echo "==> [control] Control-plane listo"
