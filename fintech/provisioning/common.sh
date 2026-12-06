#!/usr/bin/env bash
# Base común para control-plane y worker: kernel, containerd, kubeadm/kubelet/kubectl, Docker (build).
set -euo pipefail

NODE_IP="${1:-}"
export DEBIAN_FRONTEND=noninteractive

echo "==> [common] DNS y mirrors APT (evita fallos de resolución en VMs libvirt)"
# systemd-resolved a veces queda sin uplink DNS usable en este lab.
resolvectl dns eth0 8.8.8.8 1.1.1.1 2>/dev/null || true
resolvectl dns eth1 8.8.8.8 1.1.1.1 2>/dev/null || true
# Fallback estático por si el stub no reenvía
rm -f /etc/resolv.conf
printf 'nameserver 8.8.8.8\nnameserver 1.1.1.1\noptions edns0\n' >/etc/resolv.conf

# La box generic/ubuntu2204 usa mirrors.edge.kernel.org; preferimos archive.ubuntu.com
if [[ -f /etc/apt/sources.list ]]; then
  sed -i 's|https\?://mirrors\.edge\.kernel\.org/ubuntu|http://archive.ubuntu.com/ubuntu|g' /etc/apt/sources.list
  sed -i 's|https\?://mirrors\.kernel\.org/ubuntu|http://archive.ubuntu.com/ubuntu|g' /etc/apt/sources.list
fi

echo "==> [common] Desactivar swap (kubelet no arranca con swap activo)"
swapoff -a || true
# Cubrir tanto "swap" genérico como /swap.img de Ubuntu
sed -i '/\sswap\s/s/^/#/' /etc/fstab || true
sed -i 's|^/swap.img|# /swap.img|' /etc/fstab || true
# Persistente ante reinicios: servicio one-shot por si fstab falla
cat >/etc/systemd/system/disable-swap.service <<'UNIT'
[Unit]
Description=Disable swap for Kubernetes
Before=kubelet.service
After=local-fs.target

[Service]
Type=oneshot
ExecStart=/sbin/swapoff -a
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now disable-swap.service

echo "==> [common] Módulos y sysctl para Kubernetes"
cat >/etc/modules-load.d/k8s.conf <<'EOF'
overlay
br_netfilter
EOF
modprobe overlay || true
modprobe br_netfilter || true

cat >/etc/sysctl.d/99-kubernetes.conf <<'EOF'
net.bridge.bridge-nf-call-iptables  = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward                 = 1
EOF
sysctl --system >/dev/null || true

echo "==> [common] Paquetes base"
apt-get update -qq
apt-get install -y -qq apt-transport-https ca-certificates curl gnupg lsb-release \
  software-properties-common conntrack socat

echo "==> [common] containerd"
apt-get install -y -qq containerd
mkdir -p /etc/containerd
containerd config default >/etc/containerd/config.toml
# SystemdCgroup requerido por kubelet
sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
systemctl enable --now containerd
systemctl restart containerd

echo "==> [common] Repositorio Kubernetes (pkgs.k8s.io v1.31)"
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.31/deb/Release.key \
  | gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
chmod 0644 /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.31/deb/ /' \
  >/etc/apt/sources.list.d/kubernetes.list
apt-get update -qq
apt-get install -y -qq kubelet kubeadm kubectl
apt-mark hold kubelet kubeadm kubectl
systemctl enable kubelet

# Fijar IP del nodo en la red privada (evita que kubelet use la NAT 10.0.2.x)
if [[ -n "${NODE_IP}" ]]; then
  echo "KUBELET_EXTRA_ARGS=--node-ip=${NODE_IP}" >/etc/default/kubelet
  systemctl daemon-reload
fi

# Las imágenes se construyen en el anfitrión (Docker del host) y se
# importan en containerd de cada nodo con ctr. Así se evita el conflicto
# entre el paquete containerd de Ubuntu y containerd.io de Docker CE.

echo "==> [common] Listo en $(hostname)"
