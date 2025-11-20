#!/bin/bash
# Run Postman collection against running BlackNode stack
# Usage: ./scripts/run_postman.sh [host] [port]
set -e
HOST=${1:-localhost}
PORT=${2:-8000}
COLLECTION=postman/BlackNode.postman_collection.json

if ! command -v newman &> /dev/null; then
  echo "[!] newman not found. Please install with: npm install -g newman"
  exit 1
fi

echo "[i] Running Postman collection against http://$HOST:$PORT ..."
newman run "$COLLECTION" --env-var host=$HOST --env-var port=$PORT --insecure
