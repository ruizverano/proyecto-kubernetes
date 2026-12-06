#!/bin/bash
set -euo pipefail
CLUSTER=fintech-act3
REGION=us-east-1
NG=fintech-workers

aws eks update-kubeconfig --region "$REGION" --name "$CLUSTER"

echo "== Add-on EBS CSI =="
aws eks create-addon --cluster-name "$CLUSTER" --addon-name aws-ebs-csi-driver 2>/dev/null || \
  echo "(addon ya existe o en curso)"
aws eks wait addon-active --cluster-name "$CLUSTER" --addon-name aws-ebs-csi-driver

echo "== IMDS hop limit 2 en nodos del node group =="
for id in $(aws ec2 describe-instances \
  --filters Name=tag:eks:nodegroup-name,Values="$NG" Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].InstanceId' --output text); do
  echo "  $id"
  aws ec2 modify-instance-metadata-options --instance-id "$id" \
    --http-put-response-hop-limit 2 --http-endpoint enabled >/dev/null
done
kubectl -n kube-system rollout restart deployment/ebs-csi-controller 2>/dev/null || true
sleep 5

echo "== NetworkPolicy en VPC CNI =="
aws eks create-addon --cluster-name "$CLUSTER" --addon-name vpc-cni \
  --configuration-values '{"enableNetworkPolicy":"true"}' --resolve-conflicts OVERWRITE 2>/dev/null || \
  aws eks update-addon --cluster-name "$CLUSTER" --addon-name vpc-cni \
  --configuration-values '{"enableNetworkPolicy":"true"}' --resolve-conflicts OVERWRITE 2>/dev/null || true
aws eks wait addon-active --cluster-name "$CLUSTER" --addon-name vpc-cni || true

echo "== Limpiar namespace fintech anterior (si existe) =="
kubectl delete namespace fintech --wait=true --timeout=180s 2>/dev/null || true

echo "== Namespace + secret BD =="
kubectl create namespace fintech --dry-run=client -o yaml | kubectl apply -f -
kubectl -n fintech create secret generic db-credentials \
  --from-literal=DB_USER=fintech \
  --from-literal=DB_PASSWORD="$(openssl rand -hex 16)"

echo "== Aplicar manifiestos =="
# Prefer unzipped folder; fallback to yaml all-in-one if present
if [ -d k8s-eks ]; then
  kubectl apply -f k8s-eks/
elif [ -f fintech-eks-all.yaml ]; then
  kubectl apply -f fintech-eks-all.yaml
else
  echo "Falta k8s-eks/ o fintech-eks-all.yaml en el directorio actual" >&2
  exit 1
fi

echo "== Esperar rollouts =="
kubectl -n fintech rollout status deployment/postgres --timeout=300s
kubectl -n fintech rollout status deployment/backend --timeout=300s
kubectl -n fintech rollout status deployment/frontend --timeout=300s

echo "== Estado =="
kubectl -n fintech get pods,pvc,svc
HOST=$(kubectl -n fintech get svc frontend -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
echo "HOST=$HOST"
if [ -n "$HOST" ]; then
  for i in 1 2 3 4 5 6; do
    code=$(curl -sS -o /tmp/health.json -w "%{http_code}" "http://$HOST/api/health" || true)
    echo "health attempt $i -> HTTP $code $(cat /tmp/health.json 2>/dev/null)"
    [ "$code" = "200" ] && break
    sleep 10
  done
fi
