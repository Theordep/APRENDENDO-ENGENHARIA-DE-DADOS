#!/usr/bin/env bash
# Carregar no WSL antes de trabalhar no projeto:
#   source scripts/wsl-env.sh

export PATH="/home/pedroalmeida/.local/bin:/usr/bin:${PATH}"
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PROJECT_ROOT="/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS"
export SPARK_LOCAL_DIRS="${PROJECT_ROOT}/.tmp/spark"
mkdir -p "${PROJECT_ROOT}/.tmp/spark" 2>/dev/null || true
export DATABASE_URL="postgresql://entregasatc:entregasatc_dev@localhost:5433/entregasatc"
export POSTGRES_PORT="5433"
export MINIO_ENDPOINT="http://localhost:9090"

alias docker='/usr/bin/docker'
alias dcompose='/usr/bin/docker compose -f docker/docker-compose.yml'

cd "$PROJECT_ROOT" 2>/dev/null || true

# Inicia Docker se necessário (imprime prompt do sudo — normal)
if ! pgrep -x dockerd >/dev/null 2>&1; then
  bash "$PROJECT_ROOT/scripts/start-docker.sh" 2>/dev/null || true
fi

echo "EntregaSATC env OK — $(python3 --version 2>/dev/null), $(uv --version 2>/dev/null), $(java -version 2>&1 | head -1)"
