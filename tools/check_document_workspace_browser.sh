#!/usr/bin/env bash
# Run the real-Chrome console audit separately from the package gate.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../typescript"
npm ci
npm run test:e2e
