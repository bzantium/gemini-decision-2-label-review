#!/usr/bin/env bash
# Search history and working tree for secrets before making the repo public. Any hit needs a look.
cd "$(dirname "$0")/.."
P='(token|secret|password|api_key)["'"'"' ]*[:=]|hf_[A-Za-z0-9]{20}|gh[pousr]_[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20}|BEGIN [A-Z ]*PRIVATE KEY|"private_key"|client_email|eyJ[A-Za-z0-9_-]{10,}\.eyJ'
echo "== history (all branches)"; git log -p --all -- . ':!scripts/check_secrets.sh' | grep -inE "$P" || echo "none"
echo "== working tree"; grep -rinE "$P" --exclude-dir=.git --exclude-dir=.venv --exclude-dir=.cache --exclude=check_secrets.sh . || echo "none"
if command -v gitleaks >/dev/null; then gitleaks git . && gitleaks dir .; fi
# Private locations: home paths and tailnet host names or addresses (100.64.0.0/10).
H="$HOME|/home/[a-z_][a-z0-9_-]*/|/Users/[A-Za-z0-9_-]+/|\.ts\.net|\b100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]+\.[0-9]+\b"
echo "== private paths and hosts, working tree"; grep -rnIE "$H" --exclude-dir=.git --exclude-dir=.venv --exclude-dir=.cache --exclude=check_secrets.sh . | cut -c1-160 || echo "none"
echo "== private paths and hosts, commits that add or remove them"; git log --all --format='%h %s' -G "$H" -- . ':!scripts/check_secrets.sh' | cut -c1-120 || echo "none"
