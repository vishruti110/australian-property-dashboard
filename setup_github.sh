#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────
# setup_github.sh
#
# One-shot script to push the Australian Property Market Dashboard to a
# fresh public GitHub repo named "australian-property-dashboard".
#
# Prereqs (one-time per machine):
#   1. Install GitHub CLI:           brew install gh
#   2. Authenticate:                 gh auth login
#      (choose GitHub.com → HTTPS → Login with web browser)
#
# Run from the project folder:
#   cd "~/Documents/Property_Project/Australian Property Market Dashboard"
#   bash setup_github.sh
#
# To use a different repo name or visibility, edit the two variables below.
# ─────────────────────────────────────────────────────────────────────────

set -euo pipefail

REPO_NAME="australian-property-dashboard"
VISIBILITY="public"            # "public" or "private"
DESCRIPTION="Power BI dashboard for the Australian property market — median price trends, rental yield, and affordability across all 8 states & territories. Built on ABS, RBA, CoreLogic & SQM data."

cyan()  { printf "\033[36m%s\033[0m\n" "$*"; }
green() { printf "\033[32m%s\033[0m\n" "$*"; }
red()   { printf "\033[31m%s\033[0m\n" "$*" >&2; }

# ── Pre-flight checks ────────────────────────────────────────────────────
command -v git >/dev/null 2>&1 || { red "git not found — install with 'xcode-select --install'."; exit 1; }
command -v gh  >/dev/null 2>&1 || { red "gh CLI not found — install with 'brew install gh' then 'gh auth login'."; exit 1; }
gh auth status >/dev/null 2>&1 || { red "gh CLI not authenticated — run 'gh auth login' first."; exit 1; }

# ── Ensure git repo + initial commit exist ───────────────────────────────
# Cowork's sandbox may have left an empty .git/ behind; if there are no
# commits we start fresh so the script is idempotent.
if [[ -d .git ]] && [[ -z "$(git log --oneline 2>/dev/null)" ]]; then
  cyan "→ replacing empty .git/ from sandbox prep"
  rm -rf .git
fi

if [[ ! -d .git ]]; then
  cyan "→ git init"
  git init -b main >/dev/null
fi

if [[ -z "$(git config user.email)" ]]; then
  red "git user.email not set — run:"
  red "  git config --global user.email 'you@example.com'"
  red "  git config --global user.name  'Your Name'"
  exit 1
fi

if [[ -z "$(git log --oneline 2>/dev/null)" ]]; then
  cyan "→ initial commit"
  git add .
  git commit -m "Initial commit: Australian Property Market dashboard

Power BI portfolio package covering median price trends, rental yield, and
affordability across all 8 Australian states & territories (2014Q1-2025Q1).

- 8-table star schema in data/ (ABS RPPI, ABS dwelling values, household
  income, lending, CoreLogic/SQM yields, affordability)
- 20+ DAX measures documented in docs/dax_measures.md
- Self-contained Plotly HTML dashboard in dashboard/index.html
- 4 high-resolution Power BI mockup screenshots
- Build scripts (Python) regenerate the dataset, screenshots, and HTML
- Full Power BI Desktop setup guide in powerbi/powerbi_setup.md"
fi

# ── Create remote repo + push ────────────────────────────────────────────
if gh repo view "$REPO_NAME" >/dev/null 2>&1; then
  cyan "→ repo $REPO_NAME already exists on your account; adding remote and pushing"
  USER=$(gh api user -q .login)
  git remote get-url origin >/dev/null 2>&1 || \
    git remote add origin "https://github.com/$USER/$REPO_NAME.git"
  git push -u origin main
else
  cyan "→ creating $VISIBILITY repo $REPO_NAME and pushing"
  gh repo create "$REPO_NAME" \
    --"$VISIBILITY" \
    --source=. \
    --remote=origin \
    --description="$DESCRIPTION" \
    --push
fi

URL="$(gh repo view --json url -q .url)"
green "✓ Done!  $URL"
echo
cyan "Next:"
echo "  • Add topics:    gh repo edit --add-topic powerbi --add-topic data-visualization --add-topic australia"
echo "  • Enable Pages:  Settings → Pages → Source: main → / (root) → Save"
echo "                   then visit  $URL/blob/main/dashboard/index.html"
