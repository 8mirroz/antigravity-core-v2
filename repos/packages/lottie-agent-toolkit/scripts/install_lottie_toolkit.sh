#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

command -v node >/dev/null 2>&1 || fail "Node.js not found. Install Node 22 LTS through the existing managed toolchain."
command -v corepack >/dev/null 2>&1 || fail "corepack not found. Use a Node distribution that includes Corepack."

NODE_VERSION="$(node -p "process.versions.node")"
NODE_MAJOR="${NODE_VERSION%%.*}"
if [ "$NODE_MAJOR" -lt 18 ]; then
  fail "Node >=18.17 is required; Node 22 is preferred. Found $NODE_VERSION."
fi

corepack enable

PNPM_FALLBACK=0
if ! corepack prepare pnpm@10.15.0 --activate; then
  printf '%s\n' 'WARN: Corepack could not activate pnpm@10.15.0; using a temporary pinned npm exec fallback.' >&2
  PNPM_FALLBACK=1
fi

pnpm_cmd() {
  if [ "$PNPM_FALLBACK" -eq 1 ]; then
    npm exec --yes --package=pnpm@10.15.0 -- pnpm "$@"
  else
    pnpm "$@"
  fi
}

if [ -f pnpm-lock.yaml ]; then
  pnpm_cmd install --frozen-lockfile
else
  pnpm_cmd install
  pnpm_cmd add -D \
    @lottiefiles/dotlottie-io \
    @lottiefiles/relottie \
    @lottiefiles/relottie-cli \
    @lottiefiles/relottie-extract-features \
    @lottiefiles/relottie-metadata
fi

pnpm_cmd run doctor

printf '\nToolkit installed at: %s\n' "$ROOT"
printf 'Next: copy skills/ and configs/ into the governed Agent OS locations.\n'
