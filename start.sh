#!/usr/bin/env bash
# Seed's one-line start for a Mac with no AI agent yet:
#
#   curl -fsSL https://raw.githubusercontent.com/beejsbj/seed/main/start.sh | bash
#
# It installs Homebrew (if missing) and T3 Code, downloads Seed to ~/seed-setup, copies
# the "set me up" sentence to the clipboard and opens T3. It never signs in to anything,
# and it changes nothing else. Running it again skips what's already there.
set -euo pipefail

SEED_URL="https://github.com/beejsbj/seed"
SEED_TARBALL="$SEED_URL/archive/refs/heads/main.tar.gz"
SEED_DIR="${SEED_DIR:-$HOME/seed-setup}"
T3_BUNDLE_ID="com.t3tools.t3code"
SENTENCE="Set me up from $SEED_URL (it is already downloaded to ~/seed-setup)."

say()  { printf '\n\033[1m%s\033[0m\n' "$*"; }
info() { printf '  %s\n' "$*"; }
fail() { printf '\n\033[1mStopped:\033[0m %s\n' "$*" >&2; exit 1; }

# Read answers from the keyboard even when this script itself arrives through a pipe.
ask() {
  local reply=""
  if [ -n "${SEED_ANSWER:-}" ]; then  # for tests and unattended runs
    printf '%s' "$SEED_ANSWER"
    return 0
  fi
  if [ -r /dev/tty ]; then
    read -r -p "$1 " reply </dev/tty || true
  fi
  printf '%s' "$reply"
}

if [ "$(uname -s)" != "Darwin" ]; then
  say "This one-line start is for Macs."
  info "On this computer, follow the README's click-by-click start instead:"
  info "$SEED_URL#start"
  exit 0
fi

say "Seed will get this Mac ready for its AI setup."
info "1. Install Homebrew, if it's missing. It may ask for your Mac password."
info "2. Install T3 Code, if it's missing."
info "3. Download Seed to ~/seed-setup."
info "4. Open T3 Code, with your first message ready to paste."
info "It doesn't sign in to anything or change anything else."
answer="$(ask "Go ahead? [Y/n]")"
case "$answer" in
  n|N|no|No|NO) info "Nothing was changed."; exit 0 ;;
esac

# 1. Homebrew
find_brew() {
  for candidate in "$(command -v brew 2>/dev/null || true)" /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
      printf '%s' "$candidate"
      return 0
    fi
  done
  return 1
}

say "1. Homebrew"
if BREW="$(find_brew)"; then
  info "Already installed: $BREW"
else
  info "Installing Homebrew from brew.sh. Type your Mac password when it asks; nothing shows as you type."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" </dev/tty
  BREW="$(find_brew)" || fail "Homebrew didn't install. Open https://brew.sh and try again."
fi
eval "$("$BREW" shellenv)"

# 2. T3 Code
t3_app() {
  local app
  for app in /Applications/T3\ Code*.app "$HOME"/Applications/T3\ Code*.app; do
    if [ -d "$app" ]; then
      printf '%s' "$app"
      return 0
    fi
  done
  return 1
}

say "2. T3 Code"
if APP="$(t3_app)"; then
  info "Already installed: $APP"
else
  info "Installing T3 Code with Homebrew."
  "$BREW" install --cask t3-code
  APP="$(t3_app)" || fail "T3 Code didn't install. Download it from https://t3.codes/download instead, then run this again."
fi

# 3. Seed
say "3. Seed"
if [ -f "$SEED_DIR/SETUP.md" ] && [ -f "$SEED_DIR/.setup-copy" ]; then
  info "Already downloaded: $SEED_DIR"
elif [ -e "$SEED_DIR" ] && [ -n "$(ls -A "$SEED_DIR" 2>/dev/null)" ]; then
  fail "$SEED_DIR already exists with other files in it. Move or rename it, then run this again."
else
  mkdir -p "$SEED_DIR"
  curl -fsSL "$SEED_TARBALL" | tar -xz -C "$SEED_DIR" --strip-components=1 \
    || fail "Couldn't download Seed from $SEED_URL. Check the internet connection and run this again."
  [ -f "$SEED_DIR/SETUP.md" ] || fail "The download looks incomplete: $SEED_DIR/SETUP.md is missing."
  touch "$SEED_DIR/.setup-copy"  # marks this folder as the setup copy, so setup may delete it at the end
  info "Downloaded to $SEED_DIR"
fi

# 4. Open T3 with the first message ready
say "4. Opening T3 Code"
printf '%s' "$SENTENCE" | pbcopy
open -b "$T3_BUNDLE_ID" 2>/dev/null || open "$APP"

say "Now, in T3 Code:"
info "1. If it offers T3 Connect, choose Skip for now."
info "2. On the Welcome page, choose Set up next to the AI you pay for, and sign in."
info "   Claude Code installs from there; for ChatGPT (Codex), Gemini (Antigravity) and others,"
info "   choose Add more agents."
info "3. Choose Start, then start a new chat with no project."
info "   To talk instead of type, use the microphone in the message box. If it asks, choose"
info "   Settings, Voice, Transcribe with: this computer."
info "4. Paste with Command-V and press Return. Your first message is already copied:"
info "   \"$SENTENCE\""
info "Your agent does the rest, and tells you when it needs you."
