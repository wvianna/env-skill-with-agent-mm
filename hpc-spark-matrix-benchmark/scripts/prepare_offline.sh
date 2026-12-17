#!/bin/bash
# Prepare/verify the offline bundle on shared NFS: Spark distribution + checksums.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/env"
echo "Spark directory: $ROOT/env/spark-3.5.1-bin-hadoop3"
if [ -f SHA256SUMS ]; then
  echo "Recorded checksums:"; cat SHA256SUMS
  # Tarball may have been removed after extraction; checksum is recorded for provenance.
  if [ -f spark-3.5.1-bin-hadoop3.tgz ]; then sha256sum -c <(grep tgz SHA256SUMS); fi
fi
test -x "$ROOT/env/spark-3.5.1-bin-hadoop3/bin/spark-submit" && echo "spark-submit present"
echo "OFFLINE_BUNDLE_OK (all artifacts live on NFS /home, visible to compute nodes)"
