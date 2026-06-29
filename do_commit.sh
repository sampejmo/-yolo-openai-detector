#!/bin/bash
set -euo pipefail
cd /home/aleksandarilic/projects/yolo-openai-detector
rm -f migrate.sh
git add -A
git restore --staged migrate.sh 2>/dev/null || true
git commit -F - <<'MSG'
[WO-0] Project setup and constitution

Establish repository scaffold, AGENTS.md constitution, architecture
and API compatibility docs, pyproject.toml, and baseline pytest.
Migrate project to GitHub repository.
MSG
