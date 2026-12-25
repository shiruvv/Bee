#!/usr/bin/env bash
set -euo pipefail
mkdir -p backups
npx wrangler d1 export bee-beauty --remote --output "backups/d1-$(date +%Y%m%d-%H%M%S).sql"
echo "SQL export complete. Back up R2 objects privately using Cloudflare dashboard or S3-compatible tooling. Never commit backups."
