#!/bin/bash
# Kill any process on port 8000, then start one Uvicorn server.
# Run from project root: ./scripts/start-server.sh

cd "$(dirname "$0")/.."
PORT=8000

echo "Checking port $PORT..."
PIDS=$(lsof -ti :$PORT 2>/dev/null)
if [ -n "$PIDS" ]; then
  echo "Killing process(es) on port $PORT: $PIDS"
  kill $PIDS 2>/dev/null
  sleep 2
fi

if lsof -i :$PORT >/dev/null 2>&1; then
  echo "Port $PORT still in use. Force kill:"
  kill -9 $(lsof -ti :$PORT) 2>/dev/null
  sleep 1
fi

echo "Starting Uvicorn..."
exec python3 -m uvicorn api.main:app --reload --host 0.0.0.0 --port $PORT
