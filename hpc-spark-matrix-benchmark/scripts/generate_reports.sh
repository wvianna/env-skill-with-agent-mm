#!/bin/bash
# Regenerate consolidated tables, figures, Markdown/HTML/PDF reports and article.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/scripts/generate_reports.py"
