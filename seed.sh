#!/usr/bin/env bash
# The mechanical half of setup. SETUP.md says when to run each command; the agent keeps the
# conversation, the decisions and the sign-ins. Every command is safe to run again.
#
#   bash ~/seed-setup/seed.sh <command> [arguments]
#
#   bootstrap                    outside T3: install T3 Code, open it, copy the first message; then stop
#   look                         read-only survey of this computer
#   voice                        FluidVoice, so they can talk instead of type (needs Homebrew)
#   agent-tools                  the CUA driver and Ardia, so the agent can click and browse for them
#   foundation                   Git, Node, Python, Bash and T3 Code (needs Homebrew)
#   provider claude|codex        a provider's command-line tool, standalone
#   shell-env                    PATH and agent defaults in the shell startup files
#   workspace DIR NAME LANGUAGE  create the workspace from home/ (DIR must be new or empty)
#   tools [--no-whatsapp]        every tool from SETUP.md step 3
#   link DIR                     house rules and skills into every provider
#   wacli-sync                   keep WhatsApp current in the background
#   apps                         agent apps: running, at login, where their commands come from
#   quit-app NAME                quit an app and take it out of Login Items
#   trash-app NAME --confirmed   move an app to the Trash (only after the person's yes)
#   check [DIR] [--no-whatsapp]  every check, PASS or FAIL
#   finish DIR                   leftover check, then remove ~/seed-setup
#
# Written for the bash 3.2 that macOS ships, because it may run before a newer Bash exists.
set -uo pipefail

SEED_DIR="${SEED_DIR:-$HOME/seed-setup}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BEGIN_MARK="# >>> computer setup >>>"
END_MARK="# <<< computer setup <<<"
AGENT_APPS="Claude ChatGPT Codex Cursor Windsurf Antigravity Copilot OpenCode"
RULE_TARGETS=".claude/CLAUDE.md .codex/AGENTS.md .config/opencode/AGENTS.md .gemini/AGENTS.md .pi/agent/AGENTS.md"
SKILL_ROOTS=".claude/skills .agents/skills .gemini/config/skills"
PLIST_LABEL="local.wacli-sync"

FAILS=0
pass() { printf 'PASS  %s\n' "$*"; }
fail() { printf 'FAIL  %s\n' "$*"; FAILS=$((FAILS + 1)); }
skip() { printf 'SKIP  %s\n' "$*"; }
note() { printf '      %s\n' "$*"; }
die()  { printf 'STOP  %s\n' "$*" >&2; exit 2; }
have() { command -v "$1" >/dev/null 2>&1; }

login_shell() {  # the account's login shell; $SHELL stays stale until the next login
  local s
  s="$(dscl . -read "/Users/$(id -un)" UserShell 2>/dev/null | awk '{print $2}')"
  printf '%s' "${s:-${SHELL:-unknown}}"
}

brew_bin() {
  local b
  for b in "$(command -v brew 2>/dev/null || true)" /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [ -n "$b" ] && [ -x "$b" ]; then printf '%s' "$b"; return 0; fi
  done
  return 1
}

need_brew() {
  BREW="$(brew_bin)" || {
    printf 'NEEDS-PERSON  Homebrew is missing. Ask them to paste this into Terminal (it asks for the Mac password):\n'
    printf '      /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"\n'
    printf '      If a "Command Line Developer Tools" window opens, they click Install and wait. Then run this again.\n'
    exit 3
  }
  eval "$("$BREW" shellenv)"
}

version_at_least() {  # version_at_least "3.12.1" 3 10
  local major minor
  major="$(printf '%s' "$1" | sed -E 's/^[^0-9]*([0-9]+).*/\1/')"
  minor="$(printf '%s' "$1" | sed -E 's/^[^0-9]*[0-9]+\.([0-9]+).*/\1/')"
  case "$minor" in ''|*[!0-9]*) minor=0 ;; esac
  [ "$major" -gt "$2" ] || { [ "$major" -eq "$2" ] && [ "$minor" -ge "$3" ]; }
}

app_path() {  # app_path "T3 Code"  -> first matching .app
  local a
  for a in "/Applications/$1"*.app "$HOME/Applications/$1"*.app; do
    if [ -d "$a" ]; then printf '%s' "$a"; return 0; fi
  done
  return 1
}

# --- bootstrap: get into T3 from any other agent ------------------------------------------------

cmd_bootstrap() {
  need_brew
  brew_cask "T3 Code" t3-code
  [ "$FAILS" -eq 0 ] || return 1
  printf '%s' "Set me up from https://github.com/beejsbj/seed (it is already downloaded to ~/seed-setup)." | pbcopy
  open -b com.t3tools.t3code 2>/dev/null || open "$(app_path "T3 Code")"
  pass "T3 Code is open, and the first message is on the clipboard"
  printf 'NEEDS-PERSON  In T3: choose Skip for now at T3 Connect; choose Set up next to your AI plan and sign in;\n'
  printf '      choose Start; start a new chat with no project; paste with Command-V and press Return.\n'
  note "Then stop here. The setup carries on inside T3, from step 1."
}

# --- look ------------------------------------------------------------------------------

cmd_look() {
  echo "os: $(sw_vers -productName 2>/dev/null) $(sw_vers -productVersion 2>/dev/null) ($(uname -m))"
  echo "free disk: $(df -h "$HOME" | awk 'NR==2 {print $4}')"
  if xcode-select -p >/dev/null 2>&1; then echo "command line tools: yes"; else echo "command line tools: no"; fi
  local c
  for c in brew git node python3 bash t3 claude codex gwscli wacli; do
    if have "$c"; then echo "$c: $(command -v "$c")"; else echo "$c: missing"; fi
  done
  echo "login shell: $(login_shell)"
  if app_path "T3 Code" >/dev/null; then echo "T3 Code app: $(app_path "T3 Code")"; else echo "T3 Code app: missing"; fi
  echo "agent apps:"
  cmd_apps | sed 's/^/  /'
  echo "global instruction files:"
  local f
  for f in $RULE_TARGETS .gemini/GEMINI.md; do
    if [ -L "$HOME/$f" ]; then echo "  ~/$f -> $(readlink "$HOME/$f")"
    elif [ -f "$HOME/$f" ]; then echo "  ~/$f ($(wc -l < "$HOME/$f" | tr -d ' ') lines)"; fi
  done
  echo "skills folders:"
  for f in $SKILL_ROOTS .codex/skills; do
    [ -d "$HOME/$f" ] && echo "  ~/$f: $(ls "$HOME/$f" 2>/dev/null | tr '\n' ' ')"
  done
  echo "git projects (up to 3 folders deep, Library excluded):"
  find "$HOME" -maxdepth 4 -name .git -not -path "$HOME/Library/*" -not -path "$SEED_DIR/*" 2>/dev/null \
    | sed -e 's#/.git$##' -e "s#^$HOME#  ~#" | head -40
  echo "earlier setup records:"
  find "$HOME" -maxdepth 3 -path '*/Handbook/setup-*.md' -not -path "$SEED_DIR/*" 2>/dev/null | sed 's/^/  /'
  [ -f "$SEED_DIR/progress.md" ] && echo "progress file: $SEED_DIR/progress.md (resuming)"
  return 0
}

# --- voice and the agent's own tools ----------------------------------------------------------

cmd_voice() {
  need_brew
  brew_cask "FluidVoice" fluidvoice
  note "Next: they grant Microphone and Accessibility, download the default model, set the key to fn,"
  note "and set System Settings -> Keyboard -> 'Press globe key to' -> Do Nothing."
  [ "$FAILS" -eq 0 ]
}

cmd_agent_tools() {
  need_brew
  curl_install cua-driver https://cua.ai/driver/install.sh
  brew_cask "Ardia" ardia
  note "Next: they grant the CUA driver Accessibility and Screen Recording; in Ardia, import the old"
  note "browser and install the Command Line plugin. Then you can click and browse for them."
  [ "$FAILS" -eq 0 ]
}

# --- foundation and providers ------------------------------------------------------------

brew_formula() {  # brew_formula <command> <formula>
  if have "$1"; then pass "$1 already installed"; return 0; fi
  "$BREW" install "$2" >/dev/null && have "$1" && pass "$1 installed" || fail "$1: brew install $2 failed"
}

brew_cask() {  # brew_cask <app name prefix> <cask>
  if app_path "$1" >/dev/null; then pass "$1 already installed"; return 0; fi
  "$BREW" install --cask "$2" >/dev/null && app_path "$1" >/dev/null && pass "$1 installed" || fail "$1: brew install --cask $2 failed"
}

cmd_foundation() {
  need_brew
  brew_formula git git
  if have node && version_at_least "$(node --version)" 22 0; then pass "node $(node --version)"; else
    "$BREW" install node >/dev/null && pass "node installed" || fail "node: brew install node failed"; fi
  if have python3 && version_at_least "$(python3 --version 2>&1)" 3 10; then pass "$(python3 --version 2>&1)"; else
    "$BREW" install python >/dev/null && pass "python installed" || fail "python: brew install python failed"; fi
  local bash_path; bash_path="$("$BREW" --prefix)/bin/bash"
  [ -x "$bash_path" ] && pass "Homebrew bash present" || { "$BREW" install bash >/dev/null && pass "bash installed" || fail "bash: brew install bash failed"; }
  brew_cask "T3 Code" t3-code
  if [ "$(login_shell)" != "$bash_path" ]; then
    printf 'NEEDS-PERSON  Bash as the login shell. Ask them to paste these two lines into Terminal (Mac password):\n'
    grep -qx "$bash_path" /etc/shells 2>/dev/null || printf '      echo %s | sudo tee -a /etc/shells\n' "$bash_path"
    printf '      chsh -s %s\n' "$bash_path"
  fi
  [ "$FAILS" -eq 0 ]
}

cmd_provider() {
  need_brew
  case "${1:-}" in
    claude) if have claude; then pass "claude already installed: $(command -v claude)"
            else "$BREW" install --cask claude-code >/dev/null && have claude && pass "claude installed" || fail "claude: brew install --cask claude-code failed"; fi ;;
    codex)  local real; real="$(command -v codex 2>/dev/null || true)"
            if [ -n "$real" ] && ! readlink_f "$real" | grep -q '\.app/'; then pass "codex already standalone: $real"
            else "$BREW" install --cask codex >/dev/null || fail "codex: brew install --cask codex failed"
              hash -r; real="$(command -v codex 2>/dev/null || true)"
              if [ -n "$real" ] && ! readlink_f "$real" | grep -q '\.app/'; then pass "codex installed (standalone): $real"
              else fail "codex still comes from inside an app ($real). Install it from https://developers.openai.com/codex instead."; fi
            fi ;;
    *) die "provider claude|codex. For others, follow the provider's official page (SETUP.md step 2)." ;;
  esac
  [ "$FAILS" -eq 0 ]
}

readlink_f() {  # portable `readlink -f`
  local p="$1"
  while [ -L "$p" ]; do
    local t; t="$(readlink "$p")"
    case "$t" in /*) p="$t" ;; *) p="$(dirname "$p")/$t" ;; esac
  done
  printf '%s' "$p"
}

# --- shell startup files ------------------------------------------------------------------

env_block() {
  local brew_line=""
  if BREW="$(brew_bin)"; then brew_line="eval \"\$($BREW shellenv)\""; fi
  cat <<EOF
$BEGIN_MARK
# Written once by the computer setup. Agents read the defaults below; see Handbook/README.md.
$brew_line
case ":\$PATH:" in *":\$HOME/.local/bin:"*) ;; *) export PATH="\$HOME/.local/bin:\$PATH" ;; esac
export WACLI_READONLY=1
export GWSCLI_TELEMETRY_ENABLED=0
$END_MARK
EOF
}

write_block() {  # write_block FILE: replace or append the marked block
  local file="$1" tmp
  touch "$file"
  tmp="$(mktemp)"
  awk -v b="$BEGIN_MARK" -v e="$END_MARK" '$0==b{skip=1;next} $0==e{skip=0;next} !skip' "$file" > "$tmp"
  env_block >> "$tmp"
  mv "$tmp" "$file"
}

cmd_shell_env() {
  write_block "$HOME/.bashrc"
  write_block "$HOME/.zprofile"
  write_block "$HOME/.bash_profile"
  grep -q '\.bashrc' "$HOME/.bash_profile" || printf '[ -f ~/.bashrc ] && . ~/.bashrc\n' >> "$HOME/.bash_profile"
  pass "shell startup files carry PATH and agent defaults (~/.bash_profile, ~/.bashrc, ~/.zprofile)"
}

# --- workspace ------------------------------------------------------------------------------

cmd_workspace() {
  local dir="${1:-}" name="${2:-}" lang="${3:-}"
  [ -n "$dir" ] && [ -n "$name" ] && [ -n "$lang" ] || die "workspace DIR NAME LANGUAGE"
  case "$dir" in /*) ;; *) dir="$PWD/$dir" ;; esac
  if [ -e "$dir" ] && [ -n "$(ls -A "$dir" 2>/dev/null)" ]; then
    die "$dir already has files in it. Choose a new or empty folder."
  fi
  [ -d "$HERE/home" ] || die "Can't find $HERE/home"
  mkdir -p "$dir"
  cp -R "$HERE/home/." "$dir/"
  rm -rf "$dir/Board/__pycache__"
  mkdir -p "$dir/Files" "$dir/Archive"
  find "$dir" -type f \( -name '*.md' -o -name '*.html' -o -name '*.json' \) -print0 \
    | SETUP_NAME="$name" SETUP_LANG="$lang" SETUP_DIR="$dir" \
      xargs -0 perl -pi -e 's/\{Name\}/$ENV{SETUP_NAME}/g; s/\{Language\}/$ENV{SETUP_LANG}/g; s/\{Workspace\}/$ENV{SETUP_DIR}/g'
  if grep -rl -e '{Name}' -e '{Language}' -e '{Workspace}' "$dir" >/dev/null 2>&1; then fail "placeholders left in $dir"; return 1; fi
  if have git; then
    git -C "$dir" init -q -b main 2>/dev/null || git -C "$dir" init -q
    git -C "$dir" config user.name "$name"
    git -C "$dir" config user.email "home@localhost"
    git -C "$dir" add -A && git -C "$dir" commit -q -m "Start the workspace" && pass "workspace created and committed: $dir"
  else
    fail "git is missing; run foundation first"
  fi
  [ "$FAILS" -eq 0 ]
}

# --- tools ------------------------------------------------------------------------------------

curl_install() {  # curl_install <command> <script url>
  if have "$1" || [ -x "$HOME/.local/bin/$1" ]; then pass "$1 already installed"; return 0; fi
  /bin/bash -c "$(curl -fsSL "$2")"
  { have "$1" || [ -x "$HOME/.local/bin/$1" ]; } && pass "$1 installed" || fail "$1: installer from $2 failed"
}

cmd_tools() {
  need_brew
  local whatsapp=1
  [ "${1:-}" = "--no-whatsapp" ] && whatsapp=0
  curl_install gwscli https://dl.google.com/workspace-cli/install.sh
  if [ "$whatsapp" -eq 1 ]; then brew_formula wacli openclaw/tap/wacli; else skip "wacli (WhatsApp not linked)"; fi
  brew_formula remindctl steipete/tap/remindctl
  brew_formula imsg steipete/tap/imsg
  brew_formula memo antoniorodr/memo/memo
  brew_cask "Ardia" ardia
  brew_cask "Tailscale" tailscale-app
  brew_cask "FluidVoice" fluidvoice
  brew_cask "tldraw" tldraw
  curl_install cua-driver https://cua.ai/driver/install.sh
  note "Next: the sign-ins in SETUP.md step 3, in its order."
  [ "$FAILS" -eq 0 ]
}

# --- links ------------------------------------------------------------------------------------

cmd_link() {
  local dir="${1:-}"
  [ -n "$dir" ] && [ -f "$dir/Agents/AGENTS.md" ] || die "link DIR, where DIR is the workspace"
  local rules="$dir/Agents/AGENTS.md" t target
  for t in $RULE_TARGETS; do
    target="$HOME/$t"
    if [ -L "$target" ] && [ "$(readlink "$target")" = "$rules" ]; then pass "~/$t already linked"; continue; fi
    mkdir -p "$(dirname "$target")"
    if [ -e "$target" ] || [ -L "$target" ]; then
      mkdir -p "$dir/Archive/before-setup/$(dirname "$t")"
      mv "$target" "$dir/Archive/before-setup/$t"
      printf 'ARCHIVED  ~/%s -> Archive/before-setup/%s. Fold what is worth keeping into Agents/AGENTS.md under "Kept from before", and show them.\n' "$t" "$t"
    fi
    ln -s "$rules" "$target" && pass "~/$t -> Agents/AGENTS.md"
  done
  local root skill name
  for root in $SKILL_ROOTS; do
    mkdir -p "$HOME/$root"
    for skill in "$dir"/Agents/skills/*/; do
      skill="${skill%/}"; name="$(basename "$skill")"
      if [ -L "$HOME/$root/$name" ] && [ "$(readlink "$HOME/$root/$name")" = "$skill" ]; then continue; fi
      if [ -e "$HOME/$root/$name" ]; then fail "~/$root/$name already exists and isn't ours; left untouched. Ask them."; continue; fi
      ln -s "$skill" "$HOME/$root/$name"
    done
    pass "skills linked into ~/$root"
  done
  [ "$FAILS" -eq 0 ]
}

# --- wacli in the background -------------------------------------------------------------------

cmd_wacli_sync() {
  local wacli; wacli="$(command -v wacli 2>/dev/null)" || die "wacli is missing; run tools first"
  local plist="$HOME/Library/LaunchAgents/$PLIST_LABEL.plist"
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$PLIST_LABEL</string>
  <key>ProgramArguments</key><array><string>$wacli</string><string>sync</string><string>--follow</string></array>
  <key>EnvironmentVariables</key><dict><key>WACLI_READONLY</key><string>0</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/wacli-sync.log</string>
</dict>
</plist>
EOF
  launchctl bootout "gui/$(id -u)/$PLIST_LABEL" >/dev/null 2>&1 || true
  launchctl bootstrap "gui/$(id -u)" "$plist" && pass "wacli keeps WhatsApp current in the background ($PLIST_LABEL)" \
    || fail "launchctl couldn't start $PLIST_LABEL"
  [ "$FAILS" -eq 0 ]
}

# --- old agent apps ------------------------------------------------------------------------------

login_items() { osascript -e 'tell application "System Events" to get the name of every login item' 2>/dev/null || true; }

cmd_apps() {
  local items; items="$(login_items)"
  local app path running atlogin
  for app in $AGENT_APPS; do
    path="$(app_path "$app")" || continue
    running="no"; pgrep -x "$app" >/dev/null 2>&1 && running="yes"
    atlogin="no"; printf '%s' "$items" | grep -q "$app" && atlogin="yes"
    printf '%s: %s; running %s; at login %s\n' "$app" "$path" "$running" "$atlogin"
  done
  local c real
  for c in claude codex; do
    real="$(command -v "$c" 2>/dev/null)" || continue
    real="$(readlink_f "$real")"
    case "$real" in *.app/*) printf '%s command comes from inside an app: %s. Install it standalone (provider %s) before removing that app.\n' "$c" "$real" "$c" ;; esac
  done
  return 0
}

cmd_quit_app() {
  local app="${1:-}"; [ -n "$app" ] || die "quit-app NAME"
  osascript -e "tell application \"$app\" to quit" >/dev/null 2>&1 || true
  osascript -e "tell application \"System Events\" to delete (every login item whose name is \"$app\")" >/dev/null 2>&1 || true
  if pgrep -x "$app" >/dev/null 2>&1; then fail "$app is still running"; else pass "$app quit"; fi
  if login_items | grep -q "$app"; then fail "$app still opens at login"; else pass "$app no longer opens at login"; fi
  [ "$FAILS" -eq 0 ]
}

cmd_trash_app() {
  local app="${1:-}" confirmed="${2:-}"
  [ -n "$app" ] || die "trash-app NAME --confirmed"
  [ "$confirmed" = "--confirmed" ] || die "Moving $app to the Trash needs their yes for this app. Ask, then add --confirmed."
  local path; path="$(app_path "$app")" || die "$app isn't in Applications."
  local c real
  for c in claude codex; do
    real="$(command -v "$c" 2>/dev/null)" || continue
    case "$(readlink_f "$real")" in "$path"/*) die "The $c command lives inside $app. Run: seed.sh provider $c, then try again." ;; esac
  done
  cmd_quit_app "$app" >/dev/null
  osascript -e "tell application \"Finder\" to delete POSIX file \"$path\"" >/dev/null 2>&1
  if [ -d "$path" ]; then fail "$app wasn't moved to the Trash"; else pass "$app is in the Trash (not emptied; it can be put back)"; fi
  [ "$FAILS" -eq 0 ]
}

# --- checks -------------------------------------------------------------------------------------

check_cmd() {  # check_cmd <label> <command...>
  local label="$1"; shift
  if "$@" >/dev/null 2>&1; then pass "$label"; else fail "$label"; fi
}

cmd_check() {
  local dir="" whatsapp=1 a
  for a in "$@"; do case "$a" in --no-whatsapp) whatsapp=0 ;; *) dir="$a" ;; esac; done
  BREW="$(brew_bin)" && eval "$("$BREW" shellenv)" && pass "Homebrew" || fail "Homebrew"
  check_cmd "git" git --version
  if have node && version_at_least "$(node --version)" 22 0; then pass "node $(node --version)"; else fail "node 22 or newer"; fi
  if have python3 && version_at_least "$(python3 --version 2>&1)" 3 10; then pass "$(python3 --version 2>&1)"; else fail "python 3.10 or newer"; fi
  case "$(login_shell)" in */homebrew/bin/bash|/usr/local/bin/bash) pass "login shell is Homebrew bash" ;; *) fail "login shell is Homebrew bash (now $(login_shell))" ;; esac
  app_path "T3 Code" >/dev/null && pass "T3 Code app" || fail "T3 Code app"
  check_cmd "t3 command" t3 --version
  grep -q "$BEGIN_MARK" "$HOME/.bash_profile" 2>/dev/null && pass "shell startup block" || fail "shell startup block (run shell-env)"
  local tool
  for tool in gwscli remindctl imsg memo cua-driver; do
    { have "$tool" || [ -x "$HOME/.local/bin/$tool" ]; } && pass "$tool" || fail "$tool"
  done
  if [ "$whatsapp" -eq 1 ]; then
    check_cmd "wacli" wacli --version
    launchctl print "gui/$(id -u)/$PLIST_LABEL" >/dev/null 2>&1 && pass "wacli background sync" || fail "wacli background sync (run wacli-sync after linking)"
  else skip "wacli (WhatsApp not linked)"; fi
  for a in Ardia Tailscale FluidVoice tldraw; do app_path "$a" >/dev/null && pass "$a app" || fail "$a app"; done
  if [ -n "$dir" ]; then
    [ -d "$dir/.git" ] && pass "workspace is a git repository" || fail "workspace is a git repository"
    grep -rl -e '{Name}' -e '{Language}' -e '{Workspace}' "$dir" --exclude-dir=.git >/dev/null 2>&1 && fail "placeholders left in workspace" || pass "no placeholders left"
    [ -d "$dir/Files" ] && pass "Files/ exists" || fail "Files/ exists"
    local t
    for t in $RULE_TARGETS; do
      [ "$(readlink "$HOME/$t" 2>/dev/null)" = "$dir/Agents/AGENTS.md" ] && pass "~/$t linked" || fail "~/$t linked (run link)"
    done
    local root skill
    for root in $SKILL_ROOTS; do
      for skill in "$dir"/Agents/skills/*/; do
        skill="$(basename "$skill")"
        [ -e "$HOME/$root/$skill/SKILL.md" ] && pass "~/$root/$skill" || fail "~/$root/$skill (run link)"
      done
    done
    [ -f "$dir/Board/board.py" ] && [ -f "$dir/t3.json" ] && pass "Board files" || fail "Board files"
  else
    note "Add the workspace folder to check it too: seed.sh check DIR"
  fi
  printf '\n%s\n' "$([ "$FAILS" -eq 0 ] && echo "All checks pass." || echo "$FAILS check(s) failed.")"
  [ "$FAILS" -eq 0 ]
}

# --- finish ---------------------------------------------------------------------------------------

cmd_finish() {
  local dir="${1:-}"
  [ -n "$dir" ] && [ -d "$dir/.git" ] || die "finish DIR, where DIR is the workspace"
  local left
  left="$(grep -ril 'seed' "$dir" --exclude-dir=.git 2>/dev/null | grep -v '/Handbook/setup-[^/]*\.md$' || true)"
  [ -z "$left" ] && pass "nothing in the workspace points back to setup" || { fail "these files still mention it:"; printf '%s\n' "$left" | sed 's/^/      /'; }
  if have t3 && t3 project list 2>/dev/null | grep -q "seed-setup"; then fail "a T3 project points at ~/seed-setup; remove it with t3 project remove"; fi
  if [ -n "$(git -C "$dir" status --porcelain 2>/dev/null)" ]; then fail "the workspace has uncommitted changes; commit them first"; fi
  [ "$FAILS" -eq 0 ] || return 1
  if [ -f "$SEED_DIR/SETUP.md" ] && [ -f "$SEED_DIR/seed.sh" ]; then
    rm -rf "$SEED_DIR" && pass "removed $SEED_DIR"
  else
    skip "$SEED_DIR doesn't look like the setup copy; left alone"
  fi
}

# --- main ------------------------------------------------------------------------------------------

[ "$(uname -s)" = "Darwin" ] || die "seed.sh is for macOS. On other systems, follow SETUP.md's steps by hand."
command="${1:-}"; shift || true
case "$command" in
  bootstrap) cmd_bootstrap ;;
  look) cmd_look ;;
  voice) cmd_voice ;;
  agent-tools) cmd_agent_tools ;;
  foundation) cmd_foundation ;;
  provider) cmd_provider "$@" ;;
  shell-env) cmd_shell_env ;;
  workspace) cmd_workspace "$@" ;;
  tools) cmd_tools "$@" ;;
  link) cmd_link "$@" ;;
  wacli-sync) cmd_wacli_sync ;;
  apps) cmd_apps ;;
  quit-app) cmd_quit_app "$@" ;;
  trash-app) cmd_trash_app "$@" ;;
  check) cmd_check "$@" ;;
  finish) cmd_finish "$@" ;;
  *) sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
