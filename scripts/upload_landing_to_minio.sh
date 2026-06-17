#!/usr/bin/env bash
# Sincroniza data/landing/ para MinIO landing-zone
set -eu

PROJECT="${PROJECT_ROOT:-/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS}"
NETWORK=$(docker inspect entregasatc-minio --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}')

docker run --rm \
  --network "$NETWORK" \
  -v "$PROJECT/data/landing:/landing" \
  --entrypoint /bin/sh \
  minio/mc -c "
    mc alias set l http://minio:9000 minioadmin minioadmin &&
    mc mirror --overwrite /landing l/landing-zone
  "
echo "Upload landing → MinIO OK"
