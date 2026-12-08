open("backup.sh", "w").write("""#!/usr/bin/env bash
# Copy a directory to a dated tarball in ~/backups and keep the last 7.
set -euo pipefail
src=${1:?usage: backup.sh <dir>}
mkdir -p ~/backups
tar -czf ~/backups/$(basename "$src")-$(date +%F).tar.gz -C "$(dirname "$src")" "$(basename "$src")"
ls -1t ~/backups/$(basename "$src")-*.tar.gz | tail -n +8 | xargs -r rm --
""")
