#!/usr/bin/env bash
# Comprueba nodos, pods, servicios y endpoints HTTP.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/lib.sh"
cd "${ROOT}"

echo "=== Nodos del clúster ==="
ssh_control 'kubectl get nodes -o wide'

echo
echo "=== Recursos en namespace fintech ==="
ssh_control 'kubectl -n fintech get pods,svc,pvc,deploy -o wide'

echo
echo "=== Health API (${CONTROL_IP}:30050) ==="
curl -sS --connect-timeout 5 "http://${CONTROL_IP}:30050/api/health" | tee /tmp/fintech-health.json
echo

echo
echo "=== Summary API ==="
curl -sS --connect-timeout 5 "http://${CONTROL_IP}:30050/api/summary" | tee /tmp/fintech-summary.json
echo

echo
echo "=== Frontend (${CONTROL_IP}:30080) ==="
curl -sS --connect-timeout 5 -o /tmp/fintech-frontend.html -w "HTTP %{http_code}\n" "http://${CONTROL_IP}:30080/"

echo
echo "=== Proxy /api/health vía frontend ==="
curl -sS --connect-timeout 5 "http://${CONTROL_IP}:30080/api/health"
echo
