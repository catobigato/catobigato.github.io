#!/usr/bin/env bash
# =============================================================================
# catobigato.github.io — Release Script
# =============================================================================
# Verify the site builds, then stage/commit, squash, push, merge to `main`,
# tag, and sync `dev` back. Pushing `main` IS the deploy: GitHub Actions
# (.github/workflows/deploy.yml) builds the site and publishes it to GitHub
# Pages; this script waits for that run and reports the result.
#
# Same flow as catobigato.com's bin/release.sh. The source branch is
# auto-detected: run it from the branch you want to release (dev, feat/*,
# fix/*, chore/*). `main` itself and a detached HEAD are refused.
#
# SOLE COMMITTER: this repo is committed and pushed ONLY by MaggieMaomao. The
# release refuses to run unless (1) the repo-local git identity is hers (it is
# pinned when unset or wrong), (2) `origin` uses the `github-maomao` SSH alias,
# (3) that SSH key authenticates to GitHub as MaggieMaomao, and (4) every
# commit being released is authored AND committed by her. The repo is PUBLIC,
# and every commit and tag publishes its author's email, so she commits here
# with her GitHub noreply address only — never a real inbox. The release pins
# that address and refuses any commit carrying another one.
#
# The repo is public, so files being released (including PDF text) are also
# scanned for personal names before anything is committed or pushed.
#
# USAGE
#   bin/release.sh [OPTIONS]
#
# OPTIONS
#   -m, --message <msg>     Commit message for the squashed commit (required;
#                           also the merge commit message on main).
#       --squash <n>        Squash only the last N commits (default: all
#                           commits since the branch forked from main).
#       --no-squash         Skip squashing — push the branch's commits as-is.
#       --no-build          Skip the `npm run build` verification.
#       --no-watch          Don't wait for the GitHub Pages deploy run.
#       --tag-message <msg> Annotation for the git tag (default: --message).
#       --major             Bump major (e.g. v1.0.0.6 → v2.0.0.7).
#       --minor             Bump minor (e.g. v1.0.0.6 → v1.1.0.7).
#       --patch             Bump patch (e.g. v1.0.0.6 → v1.0.1.7).
#       --skip-tag          Do NOT create or push a tag.
#   -y, --yes               Skip the pre-release interactive confirmation.
#       --dry-run           Print all commands without executing.
#   -h, --help              Show this help.
#
# TAG NAMING
#   v{major}.{minor}.{patch}.{build}
#   Auto-incremented. Default bumps only the build counter. Pin a specific tag
#   with RELEASE_TAG=vX.Y.Z.A. The first release on this repo is v1.0.0.1.
#
# EXIT CODES
#   0 success; 1 pre-flight failed; 2 git conflict; 3 deploy failed;
#   4 identity or privacy check failed.
#
# TYPICAL FLOW
#   git switch dev
#   bin/release.sh -m "Add the Grade 9 science book"     # build, squash, tag, push, deploy
#   bin/release.sh --minor -m "New homepage" --yes
#   RELEASE_TAG=v1.2.0.10 bin/release.sh -m "..."
# =============================================================================
set -euo pipefail

# -----------------------------------------------------------------------------
# Colours
# -----------------------------------------------------------------------------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

# -----------------------------------------------------------------------------
# Paths, remote & the sole committer
# -----------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
GITHUB_REPO="catobigato/catobigato.github.io"
# Push through the `github-maomao` SSH alias (MaggieMaomao's key). The default
# github.com key on this machine belongs to another account.
SSH_ALIAS="github-maomao"
REMOTE_URL="git@${SSH_ALIAS}:${GITHUB_REPO}.git"
REQUIRED_GIT_USER="MaggieMaomao"
# Her GitHub noreply address: commits still link to her account, but no real
# inbox is published. (Settings → Emails on github.com shows it.)
REQUIRED_GIT_EMAIL="141160672+MaggieMaomao@users.noreply.github.com"
DEPLOY_WORKFLOW="deploy.yml"
SITE_URL="https://catobigato.github.io"

# Personal tokens that must never reach this public repo — stored as sha256 of
# the lowercase word, or of the two-word phrase joined by one space, so this
# public file never names what it protects. Files are scanned by hashing every
# word fragment of 4-7 letters and every adjacent word pair. Her GitHub handle
# ("maggiemaomao") is tolerated only in repo tooling (bin/, .github/, README) —
# anything that becomes a web page must say "maomao" instead. To add a token:
#     printf '%s' '<word or two words>' | sha256sum
PII_TOKEN_SHA256=(
    aae5be5f6474904b686f639e0fcfd2be440121cd889fa381a94b71750758345e
    9da6a208f31d2d4540370bd25186811bc5fe5664e49d07ec10bd4d6ff9859fcf
    d85135edba8dcf03d17144a635d198b461fb36cb5f34fd689bb5c6738911b20d
    14bbfb46cb710ab5cf477269d856fc79d4d5b31cfbe466a37a43b1537e0693a4
    cb49109af5f891b62b5f47561ca8b89e0ac18eafff8c8c5aa8bf331e2d65967d
    2c29e17f9aaada0edf4709a439ae808e42034118ac5e989c6d1bf346fae31ba4
    14810d1e53ba344b9696663188f3ec5ee20a290937c53ddc0b2b291a16df8b58
)

# -----------------------------------------------------------------------------
# Defaults
# -----------------------------------------------------------------------------
COMMIT_MSG=""
TAG_MSG=""
SQUASH_N=""
DO_SQUASH=true
DO_BUILD=true
DO_WATCH=true
DRY_RUN=false
ASSUME_YES=false
SOURCE_BRANCH=""
MAIN_BRANCH="main"
# main is only for tagging + deploy; dev is the integration branch, so every
# release is merged back into it.
INTEGRATION_BRANCH="dev"
BUMP_MAJOR=false
BUMP_MINOR=false
BUMP_PATCH=false
SKIP_TAG=false
STEP=0
START_TIME=$(date +%s)
RELEASED_SHA=""

declare -a STEP_NAMES=()
declare -a STEP_RESULTS=()

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
usage() {
    awk 'NR<=4 {next} /^# ={10,}$/ {exit} {sub(/^# ?/,""); print}' "$0"
    exit 0
}

info()    { echo -e "${CYAN}▶${NC} $*"; }
success() { echo -e "${GREEN}✔${NC} $*"; }
warn()    { echo -e "${YELLOW}⚠${NC}  $*"; }
error()   { echo -e "${RED}✖${NC} $*" >&2; }
dim()     { echo -e "${DIM}  $*${NC}"; }

step() {
    STEP=$((STEP + 1))
    echo ""
    echo -e "${BOLD}${CYAN}━━━ Step ${STEP}: $*${NC}"
    STEP_NAMES+=("$*")
}

record_result() { STEP_RESULTS+=("$1"); }

run() {
    if [[ "$DRY_RUN" == true ]]; then
        echo -e "  ${DIM}[dry-run]${NC} ${BOLD}$*${NC}"
    else
        "$@"
    fi
}

g() { git -C "$PROJECT_ROOT" "$@"; }


elapsed_time() {
    local secs=$(( $(date +%s) - START_TIME ))
    printf '%dm%02ds' $(( secs / 60 )) $(( secs % 60 ))
}

next_tag() {
    if [[ -n "${RELEASE_TAG:-${NEXT_TAG:-}}" ]]; then
        echo "${RELEASE_TAG:-${NEXT_TAG:-}}"
        return
    fi
    local last
    last=$(g tag --sort=-version:refname | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' | head -1 || true)
    local prefix="1.0.0" build=0
    if [[ -n "$last" ]]; then
        local body="${last#v}"
        prefix="${body%.*}"
        build="${body##*.}"
    fi
    IFS='.' read -r major minor patch _ <<< "$prefix"
    major="${major:-1}"; minor="${minor:-0}"; patch="${patch:-0}"
    if [[ "$BUMP_MAJOR" == true ]]; then
        major=$((major + 1)); minor=0; patch=0
    elif [[ "$BUMP_MINOR" == true ]]; then
        minor=$((minor + 1)); patch=0
    elif [[ "$BUMP_PATCH" == true ]]; then
        patch=$((patch + 1))
    fi
    build=$((build + 1))
    echo "v${major}.${minor}.${patch}.${build}"
}

# -----------------------------------------------------------------------------
# Argument parsing
# -----------------------------------------------------------------------------
parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            -m|--message)
                [[ -n "${2:-}" ]] || { error "--message requires a value"; exit 1; }
                COMMIT_MSG="$2"; shift 2 ;;
            --message=*) COMMIT_MSG="${1#*=}"; shift ;;
            --squash)
                [[ "${2:-}" =~ ^[0-9]+$ ]] || { error "--squash requires a number"; exit 1; }
                SQUASH_N="$2"; shift 2 ;;
            --squash=*) SQUASH_N="${1#*=}"; shift ;;
            --no-squash) DO_SQUASH=false; shift ;;
            --no-build)  DO_BUILD=false; shift ;;
            --no-watch)  DO_WATCH=false; shift ;;
            --tag-message)
                [[ -n "${2:-}" ]] || { error "--tag-message requires a value"; exit 1; }
                TAG_MSG="$2"; shift 2 ;;
            --tag-message=*) TAG_MSG="${1#*=}"; shift ;;
            --major) BUMP_MAJOR=true; shift ;;
            --minor) BUMP_MINOR=true; shift ;;
            --patch) BUMP_PATCH=true; shift ;;
            --skip-tag) SKIP_TAG=true; shift ;;
            -y|--yes) ASSUME_YES=true; shift ;;
            --dry-run) DRY_RUN=true; shift ;;
            -h|--help) usage ;;
            *)
                error "Unknown argument: $1"
                echo "Run 'bin/release.sh --help' for usage."
                exit 1 ;;
        esac
    done
    if [[ -z "$COMMIT_MSG" ]]; then
        error "--message is required (the squashed commit + merge commit message)."
        echo "Use: bin/release.sh -m \"Your release summary\""
        exit 1
    fi
    [[ -z "$TAG_MSG" ]] && TAG_MSG="$COMMIT_MSG"
    if [[ -n "$SQUASH_N" && ! "$SQUASH_N" =~ ^[1-9][0-9]*$ ]]; then
        error "--squash must be a positive number"; exit 1
    fi
}

# -----------------------------------------------------------------------------
# Sole-committer guard
# -----------------------------------------------------------------------------
# Pin the repo-local identity to MaggieMaomao + her noreply address — never
# taken from the global config, which may carry a real inbox.
ensure_identity() {
    local user email
    user=$(g config --local user.name || true)
    email=$(g config --local user.email || true)

    if [[ "$user" != "$REQUIRED_GIT_USER" ]]; then
        dim "Pinning repo user.name to ${REQUIRED_GIT_USER} (was: ${user:-<unset>})"
        g config --local user.name "$REQUIRED_GIT_USER" || { error "Could not set git user.name"; exit 4; }
    fi
    if [[ "$email" != "$REQUIRED_GIT_EMAIL" ]]; then
        dim "Pinning repo user.email to ${REQUIRED_GIT_EMAIL} (was: ${email:+a different address}${email:-<unset>})"
        g config --local user.email "$REQUIRED_GIT_EMAIL" || { error "Could not set git user.email"; exit 4; }
    fi
    # Refuse anything that would override the repo identity at commit time.
    local v
    for v in GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL; do
        if [[ -n "${!v:-}" ]]; then
            error "${v} is set in the environment and would override the repo identity. Unset it."
            exit 4
        fi
    done
}

# origin must be the github-maomao alias, and that key must BE MaggieMaomao.
ensure_push_account() {
    local actual
    actual=$(g remote get-url origin 2>/dev/null || true)
    if [[ "$actual" != "$REMOTE_URL" ]]; then
        error "origin is '${actual:-<none>}', expected '${REMOTE_URL}'."
        dim "Pushes must go through ${REQUIRED_GIT_USER}'s SSH key. Fix with:"
        dim "    git -C ${PROJECT_ROOT} remote set-url origin ${REMOTE_URL}"
        exit 4
    fi
    local pushurl
    pushurl=$(g config --get remote.origin.pushurl || true)
    if [[ -n "$pushurl" && "$pushurl" != "$REMOTE_URL" ]]; then
        error "remote.origin.pushurl is '${pushurl}' — pushes would bypass ${SSH_ALIAS}. Remove it:"
        dim "    git -C ${PROJECT_ROOT} config --unset remote.origin.pushurl"
        exit 4
    fi
    local hello
    hello=$(ssh -T -o BatchMode=yes -o ConnectTimeout=10 "git@${SSH_ALIAS}" 2>&1 || true)
    if [[ "$hello" != *"Hi ${REQUIRED_GIT_USER}!"* ]]; then
        error "SSH alias '${SSH_ALIAS}' does not authenticate as ${REQUIRED_GIT_USER}."
        dim "GitHub said: ${hello:-<no response>}"
        dim "Check ~/.ssh/config: Host ${SSH_ALIAS} must use ${REQUIRED_GIT_USER}'s key."
        exit 4
    fi
}

# Every commit in RANGE must be authored AND committed by MaggieMaomao.
ensure_commits_authored() {
    local range="$1" bad=0 line name email cname cemail sha
    while IFS=$'\t' read -r sha name email cname cemail; do
        [[ -z "$sha" ]] && continue
        if [[ "$name" != "$REQUIRED_GIT_USER" || "$cname" != "$REQUIRED_GIT_USER" \
              || "$email" != "$REQUIRED_GIT_EMAIL" || "$cemail" != "$REQUIRED_GIT_EMAIL" ]]; then
            error "Commit ${sha:0:10} is by ${name} / committed by ${cname}, or carries an email other than ${REQUIRED_GIT_USER}'s noreply address."
            bad=1
        fi
    done < <(g log --format='%H%x09%an%x09%ae%x09%cn%x09%ce' "$range")
    if [[ "$bad" == 1 ]]; then
        dim "Only ${REQUIRED_GIT_USER} (noreply address) may appear in this repo's history. Squash"
        dim "(the default) re-commits the work as her, or rewrite those commits before releasing."
        exit 4
    fi
}

# -----------------------------------------------------------------------------
# Pre-flight
# -----------------------------------------------------------------------------
preflight() {
    if [[ -n "${RELEASE_TAG:-${NEXT_TAG:-}}" && ! "${RELEASE_TAG:-${NEXT_TAG:-}}" =~ ^v[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        error "RELEASE_TAG='${RELEASE_TAG:-${NEXT_TAG:-}}' is malformed (must be vX.Y.Z.A)"
        exit 1
    fi
    if ! g rev-parse --git-dir &>/dev/null; then
        error "Not a git repository: ${PROJECT_ROOT}"; exit 1
    fi
    SOURCE_BRANCH=$(g rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")

    info "catobigato.github.io release — ${SOURCE_BRANCH:-?} → ${MAIN_BRANCH} | next tag: ${BOLD}$([[ "$SKIP_TAG" == true ]] && echo '<skipped>' || next_tag)${NC} | dry-run: ${BOLD}${DRY_RUN}${NC}"
    dim "Remote: ${REMOTE_URL}"
    echo ""

    # The identity guards run even under --dry-run: they are read-only checks
    # (plus pinning user.name), and a dry run should show a release that would fail.
    ensure_identity
    ensure_push_account
    success "Committing and pushing as ${REQUIRED_GIT_USER} (via ${SSH_ALIAS})"

    if [[ -z "$SOURCE_BRANCH" || "$SOURCE_BRANCH" == "HEAD" ]]; then
        error "Detached HEAD — check out the branch you want to release first."; exit 1
    fi
    if [[ "$SOURCE_BRANCH" == "$MAIN_BRANCH" ]]; then
        error "You are on '${MAIN_BRANCH}'. Run the release from the branch to merge INTO ${MAIN_BRANCH}."
        dim "    git switch ${INTEGRATION_BRANCH}"
        exit 1
    fi

    g fetch origin --quiet || { error "git fetch failed"; exit 1; }
    local behind
    behind=$(g rev-list --count "${SOURCE_BRANCH}..origin/${SOURCE_BRANCH}" 2>/dev/null || echo 0)
    if [[ "${behind:-0}" -gt 0 ]]; then
        # A squash that was never pushed (e.g. an earlier release stopped before
        # its push) makes local and origin diverge in HISTORY only. That is safe
        # to overwrite iff origin holds no content local lacks: every file origin
        # changed since the fork point is identical in local.
        local fork changed
        fork=$(g merge-base "$SOURCE_BRANCH" "origin/${SOURCE_BRANCH}")
        changed=$(g diff --name-only "$fork" "origin/${SOURCE_BRANCH}")
        if [[ -z "$changed" ]] || g diff --quiet "origin/${SOURCE_BRANCH}" "$SOURCE_BRANCH" -- $changed; then
            warn "origin/${SOURCE_BRANCH} differs from local in history only (an earlier squash was never pushed) — the push will replace it."
        else
            error "origin/${SOURCE_BRANCH} has ${behind} commit(s) with changes not in local ${SOURCE_BRANCH}."
            dim "    git rebase origin/${SOURCE_BRANCH}"
            exit 2
        fi
    fi
    behind=$(g rev-list --count "${MAIN_BRANCH}..origin/${MAIN_BRANCH}" 2>/dev/null || echo 0)
    if [[ "${behind:-0}" -gt 0 ]]; then
        dim "local ${MAIN_BRANCH} is ${behind} commit(s) behind origin — it will be pulled before merging."
    fi

    if [[ "$ASSUME_YES" == false && "$DRY_RUN" == false ]]; then
        echo ""
        echo -e "${BOLD}About to release:${NC}"
        dim "  message : ${COMMIT_MSG}"
        dim "  tag     : $([[ "$SKIP_TAG" == true ]] && echo '<skipped>' || next_tag)"
        dim "  squash  : $([[ "$DO_SQUASH" == true ]] && echo "yes${SQUASH_N:+ (last ${SQUASH_N})}" || echo 'no')"
        dim "  deploy  : push ${MAIN_BRANCH} → GitHub Actions → ${SITE_URL}"
        echo ""
        read -r -p "Proceed? [y/N] " ans
        [[ "$ans" =~ ^[Yy]$ ]] || { error "Aborted by user."; exit 1; }
    fi
}

# -----------------------------------------------------------------------------
# Step: verify the production build (the same build the deploy workflow runs)
# -----------------------------------------------------------------------------
do_verify_build() {
    if [[ "$DO_BUILD" == false ]]; then
        step "Verify site build (skipped — --no-build)"; record_result "skip"; return
    fi
    step "Verify site build (npm run build)"
    if [[ "$DRY_RUN" == true ]]; then
        dim "[dry-run] cd ${PROJECT_ROOT} && npm run build"; record_result "skip"; return
    fi
    local log; log=$(mktemp)
    if (cd "$PROJECT_ROOT" && npm run build) >"$log" 2>&1; then
        success "Site builds ($(grep -c . "$log") log lines)"
        rm -f "$log"; record_result "ok"
    else
        tail -30 "$log"
        error "Build failed — nothing was committed or pushed. Full log: ${log}"
        exit 1
    fi
}

# -----------------------------------------------------------------------------
# Step: stage and commit pending changes
# -----------------------------------------------------------------------------
do_stage_and_commit() {
    step "Stage and commit pending changes"
    if [[ "$DRY_RUN" == true ]]; then
        dim "[dry-run] would run: git add -A && git commit -m \"${COMMIT_MSG}\""
        record_result "skip"; return
    fi
    if g diff --quiet && g diff --cached --quiet && [[ -z "$(g ls-files --others --exclude-standard)" ]]; then
        warn "Working tree already clean — nothing to commit"
        record_result "skip"; return
    fi
    g status --short | sed 's/^/  /'
    g add -A
    if g diff --cached --name-only | grep -qE '(^|/)\.env(\..*)?$'; then
        error ".env file staged — refusing to commit secrets to a public repo."
        g diff --cached --name-only | grep -E '(^|/)\.env(\..*)?$' | sed 's/^/  /'
        g reset -q HEAD -- $(g diff --cached --name-only | grep -E '(^|/)\.env(\..*)?$') || true
        exit 1
    fi
    g commit -m "$COMMIT_MSG"
    success "Committed → $(g log -1 --oneline)"
    record_result "ok"
}

# -----------------------------------------------------------------------------
# Step: squash
# -----------------------------------------------------------------------------
do_squash() {
    if [[ "$DO_SQUASH" == false ]]; then
        warn "Skipping squash (--no-squash)"; record_result "skip"; return
    fi
    local base
    if [[ -n "$SQUASH_N" ]]; then
        step "Squash last ${SQUASH_N} commits into one"
        base="HEAD~${SQUASH_N}"
    else
        step "Squash all commits since branched from ${MAIN_BRANCH}"
        if [[ "$DRY_RUN" == true ]]; then
            dim "[dry-run] would squash $(g rev-list --count "$(g merge-base "$MAIN_BRANCH" HEAD)..HEAD") commit(s) since ${MAIN_BRANCH}"
            record_result "skip"; return
        fi
        base=$(g merge-base "$MAIN_BRANCH" HEAD)
        local count; count=$(g rev-list --count "${base}..HEAD")
        if [[ "$count" -eq 0 ]]; then
            warn "No commits to squash — ${SOURCE_BRANCH} is even with ${MAIN_BRANCH}."
            record_result "skip"; return
        fi
        dim "Merge-base: ${base:0:10}  |  Squashing ${count} commit(s)"
        g log --oneline "${base}..HEAD" | sed 's/^/  /'
    fi
    run g reset --soft "$base"
    run g commit -m "$COMMIT_MSG"
    [[ "$DRY_RUN" == false ]] && success "Squashed → $(g log -1 --oneline)"
    record_result "ok"
}

# -----------------------------------------------------------------------------
# Step: privacy scan — runs BEFORE anything is committed, so a hit leaves the
# branch exactly as it was (no squash to undo, nothing diverged)
# -----------------------------------------------------------------------------
do_privacy_scan() {
    step "Scan files being released for personal data"
    # Everything that differs from main: committed on this branch, staged,
    # unstaged and untracked.
    local -a files=()
    mapfile -t files < <( { g diff --name-only --diff-filter=ACMR "$MAIN_BRANCH";
                            g ls-files --others --exclude-standard; } | sort -u )
    if [[ ${#files[@]} -eq 0 ]]; then
        dim "No changed files."; record_result "skip"; return
    fi
    local hashes; hashes=$(IFS=','; echo "${PII_TOKEN_SHA256[*]}")
    if ! (cd "$PROJECT_ROOT" && python3 - "$hashes" "${files[@]}" <<'PY'
import hashlib, re, sys
targets = set(sys.argv[1].split(","))
WORD = re.compile(r"[a-z]+")
TOOLING = ("bin/", ".github/", "README.md")       # not part of any web page
def found(text, allow_handle=False):
    """Word fragments of 4-7 letters + adjacent word pairs, hashed and compared."""
    text = text.lower()
    if allow_handle:
        text = text.replace("maggiemaomao", " ")
    words = WORD.findall(text)
    hits = set()
    for w in set(words):
        for n in range(4, 8):
            for i in range(len(w) - n + 1):
                if hashlib.sha256(w[i:i+n].encode()).hexdigest() in targets:
                    hits.add(w)
    for a, b in zip(words, words[1:]):
        if hashlib.sha256(f"{a} {b}".encode()).hexdigest() in targets:
            hits.add(f"{a} {b}")
    return hits
problems, pdfs = [], []
for f in sys.argv[2:]:
    if f.lower().endswith(".pdf"):
        pdfs.append(f); continue
    try:
        data = open(f, "rb").read()
    except OSError:
        continue
    if b"\0" in data[:8192]:
        continue                                        # other binary assets
    for h in found(data.decode("utf-8", "ignore"), allow_handle=f.startswith(TOOLING)):
        problems.append(f"{f}: '{h}'")
if pdfs:
    try:
        import fitz
    except ImportError:
        print(f"pymupdf (fitz) is not installed — cannot scan {len(pdfs)} PDF(s). "
              "Install it: pip install pymupdf", file=sys.stderr)
        sys.exit(2)
    for f in pdfs:
        d = fitz.open(f)
        text = "".join(p.get_text() for p in d) + " " + " ".join(str(v) for v in (d.metadata or {}).values())
        for h in found(text):
            problems.append(f"{f}: '{h}'")
if problems:
    print("\n".join(problems), file=sys.stderr); sys.exit(1)
print(f"scanned {len(sys.argv) - 2} changed file(s) ({len(pdfs)} PDF) — clean")
PY
    ); then
        error "Personal data found in files being released (see above). Nothing was committed or pushed."
        dim "This repo is PUBLIC — remove or redact it, then re-run."
        exit 4
    fi
    record_result "ok"
}

# -----------------------------------------------------------------------------
# Step: authorship — every commit going to main must be MaggieMaomao's. (A
# squash re-commits as her, so this only bites with --no-squash, where no
# history was rewritten.)
# -----------------------------------------------------------------------------
do_check_authorship() {
    step "Check every released commit is ${REQUIRED_GIT_USER}'s"
    local range="${MAIN_BRANCH}..HEAD"
    if [[ "$DRY_RUN" == true ]]; then
        dim "[dry-run] would verify every commit in ${range}"; record_result "skip"; return
    fi
    local n; n=$(g rev-list --count "$range")
    if [[ "$n" -eq 0 ]]; then
        warn "Nothing to release — ${SOURCE_BRANCH} has no commits beyond ${MAIN_BRANCH}."
        record_result "skip"; return
    fi
    ensure_commits_authored "$range"
    success "All ${n} commit(s) authored + committed by ${REQUIRED_GIT_USER}"
    record_result "ok"
}

# -----------------------------------------------------------------------------
# Steps: push source, merge to main, tag, push main
# -----------------------------------------------------------------------------
do_push_source() {
    step "Push ${SOURCE_BRANCH} to origin"
    if [[ "$DO_SQUASH" == true ]]; then
        dim "History was rewritten — using --force-with-lease"
        run g push origin "$SOURCE_BRANCH" --force-with-lease
    else
        run g push origin "$SOURCE_BRANCH"
    fi
    record_result "ok"
}

do_merge_to_main() {
    step "Merge ${SOURCE_BRANCH} → ${MAIN_BRANCH}"
    run g checkout "$MAIN_BRANCH"
    run g pull --ff-only origin "$MAIN_BRANCH"
    run g merge --no-ff "$SOURCE_BRANCH" -m "Merge ${SOURCE_BRANCH}: ${COMMIT_MSG}"
    if [[ "$DRY_RUN" == false ]]; then
        RELEASED_SHA=$(g rev-parse HEAD)
        success "Merged → $(g log -1 --oneline)"
    fi
    record_result "ok"
}

do_tag() {
    if [[ "$SKIP_TAG" == true ]]; then
        warn "Skipping tag creation (--skip-tag)"; record_result "skip"; return
    fi
    local tag; tag=$(next_tag)
    step "Tag ${MAIN_BRANCH} as ${tag}"
    if [[ "$DRY_RUN" == false ]] && g rev-parse -q --verify "refs/tags/${tag}" >/dev/null; then
        error "Tag ${tag} already exists. Delete it first: git tag -d ${tag}"; exit 1
    fi
    run g tag -a "$tag" -m "$TAG_MSG"
    [[ "$DRY_RUN" == false ]] && success "Tagged: ${tag}"
    record_result "ok"
}

do_push_main() {
    step "Push ${MAIN_BRANCH} + tag to origin (triggers the Pages deploy)"
    run g push origin "$MAIN_BRANCH"
    if [[ "$SKIP_TAG" == false ]]; then
        run g push origin "refs/tags/$(next_tag_pushed)"
    fi
    record_result "ok"
}

# The tag created above (next_tag would now compute the one after it).
next_tag_pushed() {
    if [[ -n "${RELEASE_TAG:-${NEXT_TAG:-}}" ]]; then echo "${RELEASE_TAG:-${NEXT_TAG:-}}"; return; fi
    if [[ "$DRY_RUN" == true ]]; then next_tag; return; fi
    g tag --points-at HEAD | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -1
}

# -----------------------------------------------------------------------------
# Step: merge main back into dev (dev always contains everything main does)
# -----------------------------------------------------------------------------
do_sync_integration() {
    step "Sync ${INTEGRATION_BRANCH} ← ${MAIN_BRANCH}"
    if [[ "$DRY_RUN" == true ]]; then
        dim "[dry-run] git checkout ${INTEGRATION_BRANCH} && git merge ${MAIN_BRANCH} && git push origin ${INTEGRATION_BRANCH}"
        record_result "skip"; return
    fi
    local has_local=0 has_remote=0
    g show-ref --verify --quiet "refs/heads/${INTEGRATION_BRANCH}" && has_local=1
    g ls-remote --exit-code --heads origin "$INTEGRATION_BRANCH" &>/dev/null && has_remote=1
    if [[ "$has_local" == 0 && "$has_remote" == 0 ]]; then
        warn "Integration branch '${INTEGRATION_BRANCH}' does not exist — skipping."
        record_result "skip"; return
    fi
    if [[ "$has_local" == 1 ]]; then
        g checkout "$INTEGRATION_BRANCH" || { warn "Could not check out ${INTEGRATION_BRANCH}."; record_result "fail"; return; }
        g merge --ff-only "origin/${INTEGRATION_BRANCH}" 2>/dev/null || true
    else
        g checkout -b "$INTEGRATION_BRANCH" "origin/${INTEGRATION_BRANCH}" || { record_result "fail"; return; }
    fi
    if g merge --ff-only "$MAIN_BRANCH" 2>/dev/null; then
        dim "fast-forwarded ${INTEGRATION_BRANCH} to ${MAIN_BRANCH}"
    elif g merge --no-ff "$MAIN_BRANCH" -m "Merge ${MAIN_BRANCH} into ${INTEGRATION_BRANCH} (post-release sync)"; then
        dim "merged ${MAIN_BRANCH} into ${INTEGRATION_BRANCH}"
    else
        g merge --abort 2>/dev/null || true
        warn "Could not auto-merge ${MAIN_BRANCH} into ${INTEGRATION_BRANCH} (conflict). The release is done; reconcile by hand:"
        dim "    git checkout ${INTEGRATION_BRANCH} && git merge ${MAIN_BRANCH} && git push origin ${INTEGRATION_BRANCH}"
        record_result "fail"; return
    fi
    g push origin "$INTEGRATION_BRANCH" || { warn "Push of ${INTEGRATION_BRANCH} failed — push it by hand."; record_result "fail"; return; }
    success "${INTEGRATION_BRANCH} synced with ${MAIN_BRANCH} and pushed"
    record_result "ok"
}

do_return_to_source() {
    step "Switch back to ${SOURCE_BRANCH}"
    run g checkout "$SOURCE_BRANCH"
    record_result "ok"
}

# -----------------------------------------------------------------------------
# Step: wait for the GitHub Pages deploy of the released commit
# -----------------------------------------------------------------------------
do_watch_deploy() {
    step "GitHub Pages deploy"
    if [[ "$DO_WATCH" == false || "$DRY_RUN" == true ]]; then
        dim "Not watching. Progress: https://github.com/${GITHUB_REPO}/actions"
        record_result "skip"; return
    fi
    if ! command -v gh >/dev/null 2>&1; then
        warn "gh CLI not found — check https://github.com/${GITHUB_REPO}/actions"
        record_result "skip"; return
    fi
    local run_id="" i
    for i in $(seq 1 20); do
        run_id=$(gh run list -R "$GITHUB_REPO" --workflow "$DEPLOY_WORKFLOW" --commit "$RELEASED_SHA" \
                   --json databaseId --jq '.[0].databaseId' 2>/dev/null || true)
        [[ -n "$run_id" && "$run_id" != "null" ]] && break
        sleep 3
    done
    if [[ -z "$run_id" || "$run_id" == "null" ]]; then
        warn "No deploy run found for ${RELEASED_SHA:0:10} yet — check https://github.com/${GITHUB_REPO}/actions"
        record_result "skip"; return
    fi
    dim "Run: https://github.com/${GITHUB_REPO}/actions/runs/${run_id}"
    if gh run watch "$run_id" -R "$GITHUB_REPO" --exit-status --interval 10 >/dev/null 2>&1; then
        success "Deployed → ${SITE_URL}"
        record_result "ok"
    else
        error "Deploy run failed: https://github.com/${GITHUB_REPO}/actions/runs/${run_id}"
        record_result "fail"
        print_summary
        exit 3
    fi
}

# -----------------------------------------------------------------------------
# Summary
# -----------------------------------------------------------------------------
print_summary() {
    echo ""
    echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BOLD} Release Summary — catobigato.github.io${NC}"
    echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    local i
    for i in "${!STEP_NAMES[@]}"; do
        local icon
        case "${STEP_RESULTS[$i]:-?}" in
            ok)   icon="${GREEN}✔ ok${NC}" ;;
            skip) icon="${YELLOW}– skip${NC}" ;;
            fail) icon="${RED}✖ FAIL${NC}" ;;
            *)    icon="${DIM}?${NC}" ;;
        esac
        printf "%-4s  %-52s  " "$((i + 1))" "${STEP_NAMES[$i]:0:52}"
        echo -e "$icon"
    done
    if [[ "$DRY_RUN" == false ]]; then
        echo ""
        printf '  %s: %s\n' "$MAIN_BRANCH" "$(g log --oneline -1 "$MAIN_BRANCH" 2>/dev/null || echo '-')"
        printf '  %s: %s\n' "$INTEGRATION_BRANCH" "$(g log --oneline -1 "$INTEGRATION_BRANCH" 2>/dev/null || echo '-')"
        printf '  latest tag: %s\n' "$(g tag --sort=-version:refname | head -1)"
    fi
    echo -e "  Message: ${BOLD}${COMMIT_MSG}${NC}   Elapsed: ${BOLD}$(elapsed_time)${NC}"
    echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

trap 'echo ""; error "Release interrupted."; print_summary; exit 1' ERR

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
main() {
    parse_args "$@"
    preflight
    do_verify_build
    do_privacy_scan
    do_stage_and_commit
    do_squash
    do_check_authorship
    do_push_source
    do_merge_to_main
    do_tag
    do_push_main
    do_sync_integration
    do_return_to_source
    do_watch_deploy
    print_summary
    echo -e "${GREEN}${BOLD}Release complete.${NC}"
}

main "$@"
