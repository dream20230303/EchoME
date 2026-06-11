#!/bin/bash
set -e

# Production defaults (override via UVICORN_ARGS env var)
UVICORN_ARGS="${UVICORN_ARGS:---workers 2 --access-log --timeout-graceful-shutdown 30}"

# Start uvicorn in the background
uvicorn app.main:app --host 0.0.0.0 --port 8000 $UVICORN_ARGS &
UVICORN_PID=$!

# Start nginx in the background
nginx -g 'daemon off;' &
NGINX_PID=$!

# Trap signals and forward to both processes
trap 'kill $UVICORN_PID $NGINX_PID 2>/dev/null; wait' SIGTERM SIGINT

# Wait for either process to exit
wait -n $UVICORN_PID $NGINX_PID
exit $?
