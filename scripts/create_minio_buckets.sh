#!/usr/bin/env bash
# Cria buckets Medalhao no MinIO (um unico container mc)
set -eu

DOCKER="${DOCKER:-/usr/bin/docker}"
USER="${MINIO_ROOT_USER:-minioadmin}"
PASS="${MINIO_ROOT_PASSWORD:-minioadmin}"
ALIAS="entregasatc"

NETWORK=$(docker inspect entregasatc-minio --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}' 2>/dev/null || true)
ENDPOINT="http://minio:9000"
if [ -z "$NETWORK" ]; then
  NETWORK=""
  ENDPOINT="http://127.0.0.1:9090"
fi

NET_ARG=""
[ -n "$NETWORK" ] && NET_ARG="--network $NETWORK"

$DOCKER run --rm $NET_ARG --entrypoint /bin/sh minio/mc -c "
  mc alias set $ALIAS $ENDPOINT $USER $PASS &&
  mc mb -p $ALIAS/landing-zone 2>/dev/null || true &&
  mc mb -p $ALIAS/bronze 2>/dev/null || true &&
  mc mb -p $ALIAS/silver 2>/dev/null || true &&
  mc mb -p $ALIAS/gold 2>/dev/null || true &&
  mc ls $ALIAS
"

echo "Buckets MinIO OK."
