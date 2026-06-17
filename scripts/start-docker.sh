#!/usr/bin/env bash
# Inicia Docker Engine no WSL (sem Docker Desktop).
# Uso: bash scripts/start-docker.sh

set -eu

SUDO_PASS="${SUDO_PASS:-pedroalmeida}"

if pgrep -x dockerd >/dev/null 2>&1; then
  echo "Docker já está rodando."
  /usr/bin/docker ps --format "table {{.Names}}\t{{.Status}}" 2>/dev/null | head -6
  exit 0
fi

echo "Iniciando Docker..."
# A linha abaixo SEMPRE imprime o prompt do sudo — isso é normal, não travou.
echo "$SUDO_PASS" | sudo -S service docker start
sleep 2
/usr/bin/docker ps --format "table {{.Names}}\t{{.Status}}"
