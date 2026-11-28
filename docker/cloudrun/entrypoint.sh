#!/bin/sh
# Start the pinned Qdrant index in the background (restored from the baked snapshot), wait until it
# answers, then serve the UI on $PORT. One container, one process tree: Cloud Run sees uvicorn.
set -e
mkdir -p /tmp/qdrant/storage /tmp/qdrant/snapshots
cd /tmp/qdrant
QDRANT__STORAGE__STORAGE_PATH=/tmp/qdrant/storage \
QDRANT__STORAGE__SNAPSHOTS_PATH=/tmp/qdrant/snapshots \
QDRANT__SERVICE__HOST=127.0.0.1 \
QDRANT__TELEMETRY_DISABLED=true \
  qdrant --snapshot /opt/qdrant-snapshot/qdocs.snapshot:qdocs --force-snapshot &

for i in $(seq 1 60); do
  if curl -fs http://127.0.0.1:6333/collections/qdocs >/dev/null 2>&1; then break; fi
  sleep 0.5
done
curl -fs http://127.0.0.1:6333/collections/qdocs >/dev/null || { echo "qdrant did not come up" >&2; exit 1; }

cd /app
exec uvicorn qcagent.ui.app:app --host 0.0.0.0 --port "${PORT:-8080}"
