#!/usr/bin/env bash
# Build the Docker image tagged with VERSION. Usage: ./build.sh [image name] (default: app)
set -euo pipefail
cd "$(dirname "$0")"

IMAGE_NAME="${1:-app}"
IMG_VERSION="$(cat VERSION)"

docker build --pull -t "${IMAGE_NAME}:${IMG_VERSION}" .
