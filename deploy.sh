#!/usr/bin/env bash
set -euo pipefail
docker compose -f docker-compose.prod.yml down || true
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps