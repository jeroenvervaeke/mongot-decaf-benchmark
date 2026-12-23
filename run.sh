#!/usr/bin/env bash
# Benchmarks Java mongot against mongot-decaf on this machine. Needs only Docker.
# Usage: ./run.sh [options], see --help. Results go to results/<timestamp>/.
set -euo pipefail
cd "$(dirname "$0")"

DECAF_IMAGE=jeroenvervaeke/mongot-decaf:rc3.14
JAVA_IMAGE=mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812
# MongoDB Community Server 9.0.9, pinned by digest.
MONGOD_IMAGE=mongodb/mongodb-community-server@sha256:03b6ee956c1b6798d9191ee510dfab23d9af54d7faf57ffd6e0e122500cf0576
RUST_IMAGE=rust:1.95-bookworm
RUNNER_IMAGE=mongot-decaf-bench-runner:local
DOCKER_SOCK=${DOCKER_SOCK:-/var/run/docker.sock}

# Default core sets: on a CPU with two kinds of cores (Linux lists them in /sys/devices/cpu_core
# and cpu_atom), mongot and the client each get half of the fast cores and mongod the others.
# Elsewhere mongot gets the first half of the cores, and the client and mongod the second half.
# The halving assumes the fast cores are numbered without gaps, which is the usual layout.
if grep -qE "^[0-9]+-[0-9]+$" /sys/devices/cpu_core/cpus 2>/dev/null && [ -r /sys/devices/cpu_atom/cpus ]; then
  first=$(cut -d- -f1 /sys/devices/cpu_core/cpus)
  last=$(cut -d- -f2 /sys/devices/cpu_core/cpus)
  mid=$(((first + last + 1) / 2))
  SERVER_CPUS="$first-$((mid - 1))"
  CLIENT_CPUS="$mid-$last"
  MONGOD_CPUS=$(cat /sys/devices/cpu_atom/cpus)
else
  cpus=$(nproc)
  half=$((cpus / 2))
  SERVER_CPUS="0-$((half - 1))"
  CLIENT_CPUS="$half-$((cpus - 1))"
  MONGOD_CPUS=""
fi
SCRIPT=bench/window.py
OUT="results/$(date +%Y%m%dT%H%M%S)"
BUILD_ONLY=0
EXTRA=()

usage() {
  cat << EOF
Usage: ./run.sh [options]
  --decaf-image IMAGE   mongot-decaf image to test (default $DECAF_IMAGE)
  --java-image IMAGE    Java mongot image to test (default the pinned community search image)
  --rounds N            rounds per image (default 3, run in the order A B B A A B)
  --server-cpus SET     cores of the mongot under test (default $SERVER_CPUS)
  --client-cpus SET     cores of the load client (default $CLIENT_CPUS)
  --mongod-cpus SET     cores of mongod (default: the slow cores on a hybrid CPU, else the client cores)
  --out DIR             where the results go (default results/<timestamp>)
  --smoke               a quick check of the setup: 10k text docs, 1k vectors, 3 s per measurement, 1 round each
  --recall              measure the recall of approximate vector search on both images instead
  --build-only          build the load client and the runner image, then stop
Other options are passed to bench/window.py: --text-docs, --vec-docs, --secs, --warm, --mem-limit,
--java-flags, --min-free-gib, --keep-data. Run with --help after the build to see them all.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --decaf-image) DECAF_IMAGE=$2; shift 2 ;;
    --java-image) JAVA_IMAGE=$2; shift 2 ;;
    --server-cpus) SERVER_CPUS=$2; shift 2 ;;
    --client-cpus) CLIENT_CPUS=$2; shift 2 ;;
    --mongod-cpus) MONGOD_CPUS=$2; shift 2 ;;
    --out) OUT=$2; shift 2 ;;
    --smoke) EXTRA+=(--text-docs 10000 --vec-docs 1000 --secs 3 --warm 1 --rounds 1); shift ;;
    --recall) SCRIPT=bench/recall.py; shift ;;
    --build-only) BUILD_ONLY=1; shift ;;
    -h | --help) usage; exit 0 ;;
    *) EXTRA+=("$1"); shift ;;
  esac
done
MONGOD_CPUS=${MONGOD_CPUS:-$CLIENT_CPUS}

# On exit, remove the containers and give the files the runner wrote as root back to the user.
cleanup() {
  docker rm -f bench-runner bench-mongot bench-mongod > /dev/null 2>&1 || true
  if [ -d "$OUT" ]; then docker run --rm -v "$PWD:$PWD" -w "$PWD" "$RUNNER_IMAGE" chown -R "$(id -u):$(id -g)" "$OUT" work || true; fi
}
trap cleanup EXIT

# The load client is built in a container on the client cores, into work/build.
mkdir -p work/build work/image
docker run --rm --name bench-build --user "$(id -u):$(id -g)" --cpuset-cpus "$CLIENT_CPUS" \
  -e CARGO_HOME=/build/cargo -e CARGO_TARGET_DIR=/build/target -v "$PWD/loadgen:/src" -v "$PWD/work/build:/build" -w /src \
  "$RUST_IMAGE" cargo build --release --locked --quiet
cp work/build/target/release/loadgen work/image/loadgen
docker build --quiet -t "$RUNNER_IMAGE" -f Dockerfile work/image > /dev/null
[ "$BUILD_ONLY" = 1 ] && exit 0

mkdir -p "$OUT"
echo "results: $OUT (mongot on cores $SERVER_CPUS, client on $CLIENT_CPUS, mongod on $MONGOD_CPUS)"
# The runner shares the host's network and process namespaces to reach the ports and read the
# memory of the mongot process, and mounts the repository at the same path so that the paths it
# gives to Docker are valid on the host.
docker run --rm --name bench-runner --network host --pid host --cpuset-cpus "$CLIENT_CPUS" \
  -v "$DOCKER_SOCK:/var/run/docker.sock" -v "$PWD:$PWD" -w "$PWD" -e PYTHONUNBUFFERED=1 -e PYTHONDONTWRITEBYTECODE=1 "$RUNNER_IMAGE" \
  python3 "$SCRIPT" --decaf-image "$DECAF_IMAGE" --java-image "$JAVA_IMAGE" --mongod-image "$MONGOD_IMAGE" \
  --server-cpus "$SERVER_CPUS" --client-cpus "$CLIENT_CPUS" --mongod-cpus "$MONGOD_CPUS" --out "$OUT" "${EXTRA[@]}" 2>&1 | tee "$OUT/log.txt"
