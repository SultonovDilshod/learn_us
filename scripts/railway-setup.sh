#!/usr/bin/env bash
#
# Bulk-set every required environment variable for the TeachMe API and web
# services on Railway, in one go.
#
# Pre-requisites
#   1. Railway CLI v3+   (npm i -g @railway/cli)
#   2. railway login
#   3. Inside the project: railway link  (pick the right project)
#   4. Postgres + Redis plugins already added in the project
#
# Usage
#
#   # Set every API variable (auto-generates secrets and admin password):
#   ./scripts/railway-setup.sh api --service teachme-api
#
#   # Set every web variable (you must supply the API public URL):
#   API_URL=https://teachme-api-production.up.railway.app \
#     ./scripts/railway-setup.sh web --service teachme-web
#
#   # Re-run with custom values (env vars beat defaults):
#   ADMIN_EMAIL=me@example.com ADMIN_PASSWORD='my pw' \
#     ./scripts/railway-setup.sh api --service teachme-api
#
# Notes
#   - Reference variables (${{Postgres.DATABASE_URL}}) are passed verbatim;
#     Railway resolves them at runtime.
#   - The script never overwrites a variable that you already set unless
#     you pass --force.
#
set -euo pipefail

usage() {
  sed -n '2,/^set -euo/p' "$0" | sed 's/^# \{0,1\}//;s/^#$//;/^set -euo/d'
  exit 1
}

[[ $# -lt 1 ]] && usage
TARGET=$1; shift

FORCE=0
SERVICE_ARGS=()
while [[ $# -gt 0 ]]; do
  case $1 in
    --force) FORCE=1 ;;
    --service|-s)
      SERVICE_ARGS+=(--service "$2")
      shift
      ;;
    -h|--help) usage ;;
    *) SERVICE_ARGS+=("$1") ;;
  esac
  shift
done

if ! command -v railway >/dev/null; then
  echo "railway CLI not found. Install with: npm i -g @railway/cli" >&2
  exit 2
fi

PYTHON=${PYTHON:-python3}
gen() { "$PYTHON" -c "import secrets; print(secrets.token_urlsafe($1))"; }

# Set variable only if absent (or always when --force).
rset() {
  local key=$1 val=$2
  if [[ $FORCE -eq 1 ]]; then
    railway variables "${SERVICE_ARGS[@]}" --set "${key}=${val}" >/dev/null
    echo "  set     ${key}"
  else
    # Try to read; if empty/error, set it.
    local current
    current=$(railway variables "${SERVICE_ARGS[@]}" --kv 2>/dev/null \
              | awk -F= -v k="$key" '$1==k{print substr($0,index($0,"=")+1)}')
    if [[ -z "$current" ]]; then
      railway variables "${SERVICE_ARGS[@]}" --set "${key}=${val}" >/dev/null
      echo "  set     ${key}"
    else
      echo "  skip    ${key} (already set; use --force to overwrite)"
    fi
  fi
}

setup_api() {
  echo "==> Configuring API service"
  local secret jwt admin_pw
  secret=${DJANGO_SECRET_KEY:-$(gen 64)}
  jwt=${JWT_SIGNING_KEY:-$(gen 64)}
  admin_pw=${ADMIN_PASSWORD:-$(gen 24)}

  rset DJANGO_SETTINGS_MODULE   "teachme.settings.prod"
  rset DJANGO_SECRET_KEY        "$secret"
  rset JWT_SIGNING_KEY          "$jwt"
  rset DJANGO_DEBUG             "0"

  # Reference variables — Railway resolves them at runtime.
  rset DATABASE_URL             "\${{Postgres.DATABASE_URL}}"
  rset REDIS_URL                "\${{Redis.REDIS_URL}}"

  rset ADMIN_EMAIL              "${ADMIN_EMAIL:-admin@teachme.app}"
  rset ADMIN_PASSWORD           "$admin_pw"

  rset CORS_ORIGINS             "${CORS_ORIGINS:-}"
  rset CSRF_TRUSTED_ORIGINS     "${CSRF_TRUSTED_ORIGINS:-}"

  rset EMAIL_HOST               "${EMAIL_HOST:-}"
  rset EMAIL_PORT               "${EMAIL_PORT:-587}"
  rset EMAIL_HOST_USER          "${EMAIL_HOST_USER:-}"
  rset EMAIL_HOST_PASSWORD      "${EMAIL_HOST_PASSWORD:-}"
  rset EMAIL_USE_TLS            "${EMAIL_USE_TLS:-1}"
  rset DEFAULT_FROM_EMAIL       "${DEFAULT_FROM_EMAIL:-noreply@teachme.app}"

  rset GOOGLE_OAUTH_CLIENT_ID     "${GOOGLE_OAUTH_CLIENT_ID:-}"
  rset GOOGLE_OAUTH_CLIENT_SECRET "${GOOGLE_OAUTH_CLIENT_SECRET:-}"
  rset TELEGRAM_BOT_TOKEN         "${TELEGRAM_BOT_TOKEN:-}"

  echo
  echo "==> Done. Important values you should save NOW:"
  echo "    ADMIN_EMAIL    = ${ADMIN_EMAIL:-admin@teachme.app}"
  echo "    ADMIN_PASSWORD = $admin_pw"
  echo
  echo "==> Next:"
  echo "    1. Settings → Networking → Generate Domain (api gets a public URL)"
  echo "    2. After web service is up, re-run this with CORS_ORIGINS and"
  echo "       CSRF_TRUSTED_ORIGINS pointing at the web URL, e.g.:"
  echo "         CORS_ORIGINS=https://teachme-web-production.up.railway.app \\"
  echo "         CSRF_TRUSTED_ORIGINS=https://teachme-web-production.up.railway.app \\"
  echo "         ./scripts/railway-setup.sh api -s teachme-api --force"
}

setup_web() {
  echo "==> Configuring web service"
  if [[ -z "${API_URL:-}" ]]; then
    echo "API_URL is required, e.g. API_URL=https://teachme-api-production.up.railway.app" >&2
    exit 3
  fi

  rset NEXT_PUBLIC_API_URL        "${API_URL%/}/api/v1"
  rset NEXT_PUBLIC_DEFAULT_LOCALE "${LOCALE:-uz}"
  rset NODE_ENV                   "production"

  echo
  echo "==> Done. Next: Settings → Networking → Generate Domain (web)."
  echo "    Then add that URL to the API's CORS_ORIGINS and CSRF_TRUSTED_ORIGINS"
  echo "    (re-run: ./scripts/railway-setup.sh api ... --force)."
}

case "$TARGET" in
  api)  setup_api ;;
  web)  setup_web ;;
  *)    usage ;;
esac
