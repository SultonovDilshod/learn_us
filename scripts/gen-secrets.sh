#!/usr/bin/env bash
# Generate strong secrets for the TeachMe Railway deploy.
# Output is in `KEY=VALUE` form so it can be piped into `xargs` or copy-pasted
# into the Railway dashboard or CLI.
#
#   ./scripts/gen-secrets.sh                       # print to stdout
#   ./scripts/gen-secrets.sh > .secrets.local      # save (don't commit!)
#
# Each invocation prints fresh values — keep them safe.
set -euo pipefail

PYTHON=${PYTHON:-python3}

token() {
  "$PYTHON" -c "import secrets; print(secrets.token_urlsafe($1))"
}

DJANGO_SECRET_KEY=$(token 64)
JWT_SIGNING_KEY=$(token 64)
ADMIN_PASSWORD=$(token 24)

cat <<EOF
# Generated $(date -u +%FT%TZ). Keep these secret. Do not commit.
DJANGO_SECRET_KEY=$DJANGO_SECRET_KEY
JWT_SIGNING_KEY=$JWT_SIGNING_KEY
ADMIN_PASSWORD=$ADMIN_PASSWORD
EOF
