# Seed setup

You are an AI agent. The person you work for asked you to set up their computer from this repository. Follow this file from the top, once, until step 8 passes. At the end this copy of Seed is deleted and nothing named Seed remains. Everything you leave behind is theirs, and from then on you, their agent, are their support.

## How to run this

- **The setup choices are already made.** Don't offer alternatives unless a step can't work on this computer.
- **Stay out of their work.** Don't move, rename or reorganise their existing projects or files. Register projects where they are.
- **Ask in rounds.** When you need decisions, ask every question you can ask now in one message. Number each question, give your recommendation, and word it so that "yes" accepts the recommendation. Then wait for the answers.
- **They do only what you can't:** sign-ins, codes, QR scans, permission dialogs. For each one, say exactly what to click and why, one step at a time.
- **Passwords.** Commands that ask for the computer's password (the Homebrew installer, `sudo`, `chsh`) can't take it from your shell. Give them the exact command to paste into the Terminal app, wait until they say it's done, then check.
- **Never put a secret in the chat.** Inside T3, use `/secret` or the private request card. Elsewhere, let the tool ask for it in its own prompt or browser window.
- **Follow today's official instructions.** Each tool below names its official page. Read it and do what it says now, because install commands change. Prefer Homebrew where the page offers it.
- **Prove every step.** A step is done when its check passes, not when a command exits.
- **Get a specific yes before anything that can't be undone:** removing an app, deleting a file, sending a message.
- **Tested platform: macOS.** On Windows or Linux, say so before step 2, list what differs (README, "Mac first"), and ask whether to continue.

### Where Seed lives during setup, and how to resume

Seed lives in `~/seed-setup` (below, `SEED`) until step 8 deletes it. Don't put it in a temporary folder: macOS clears those, and setup may span a restart. If it isn't there yet, download it. This needs no Git:

```
mkdir -p ~/seed-setup && curl -fsSL https://github.com/beejsbj/seed/archive/refs/heads/main.tar.gz | tar -xz -C ~/seed-setup --strip-components=1
```

Keep the record in `SEED/progress.md` until the workspace exists, then in `<workspace>/Handbook/setup-<date>.md`, and leave a line in `SEED/progress.md` saying where it moved. Record:
- the answers to round 1
- each step done, and its check
- what failed, and how you fixed it.

**You are resuming** if `SEED/progress.md` exists, or a `Handbook/setup-*.md` says `Status: in progress`. Read it, skip what's done, and carry on. Setup runs once. If a workspace from an earlier, finished setup exists, stop and ask; never overwrite it.

## 1. Look, then plan

Read only. Change nothing. Find out:

- the OS and version, the chip, free disk space, and whether Homebrew, Git, Node and Python are installed
- which AI agent apps and command-line tools are installed and which are running: Claude, ChatGPT, Codex, Cursor, Windsurf, Antigravity, Copilot, OpenCode, Pi and similar. Note their memory use and whether they start at login.
- existing global agent instructions (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.config/opencode/AGENTS.md`, `~/.gemini/AGENTS.md`, `~/.gemini/GEMINI.md`, `~/.pi/agent/AGENTS.md`) and skills folders (`~/.claude/skills`, `~/.agents/skills`, `~/.gemini/config/skills`)
- where their projects are (folders with `.git`, or recent work folders)
- their current default browser, and which browsers hold their sign-ins
- whether they use WhatsApp, Apple Notes, Reminders and Messages, and roughly how much
- when the computer is usually on and open
- whether T3 Code is already installed.

Then show the plan:

- **Inside T3:** as a page, using `html_preview` and then `html_render`.
- **Elsewhere:** as a short message.

The plan covers what will be installed (steps 2–3), what will change (steps 4–5), what will be quit or removed (step 6), that it takes about 90 minutes, and which sign-ins they'll do. Say plainly:
- Agents will be able to use the websites they're signed in to, as them. They will still ask before paying, submitting or sending.
- Anything an agent reads goes to their AI provider.

Then ask round 1:

1. What should agents call you, and in which language? (Recommend: the name on the computer account, and the language they wrote in.)
2. Workspace folder. It must be new or empty. (Recommend `~/Workspace`, or `~/Home-Workspace` if that already exists.)
3. Default provider: the plan they already pay for. If there are several, the one they use most. The others are set up too.
4. Which agent apps to quit and take out of startup. (Recommend: every separate agent app found. Uninstalling is a separate yes in step 6.)
5. Link WhatsApp? wacli isn't an official WhatsApp app, so there's a small risk to the account. (Recommend yes if they want agents to find and draft messages.)
6. Phone: iPhone or Android, and set it up now? (Recommend yes.)
7. A terminal on the phone over SSH? (Recommend no, unless they want one.)
8. What time should the short daily intro come? It must be a time the computer is usually on and open. (Recommend 10:00.)

**Check:** every question has an answer, they said yes to the plan, and the answers are in `SEED/progress.md`.

## 2. Foundation, workspace, then move into T3

1. **Install the foundation.** Lines marked "paste" are for them to paste into Terminal (see "Passwords").

| What | Official page | Check |
|---|---|---|
| Homebrew (paste) | https://brew.sh, then the two "Next steps" lines it prints, which add Homebrew to the shell's PATH | in a new Terminal window, `brew --version` |
| Git | `brew install git` | `git --version` |
| Node.js, LTS | `brew install node` | `node --version` is 22 or newer |
| Python 3 | `brew install python` | `python3 --version` is 3.10 or newer |
| Bash, current, as the login shell (paste) | `brew install bash`; add `$(brew --prefix)/bin/bash` to `/etc/shells`; `chsh -s $(brew --prefix)/bin/bash` | a new Terminal window's `echo $SHELL` ends in the Homebrew bash, and `bash --version` is 5 or newer |
| T3 Code desktop | https://t3.codes, or `brew install --cask t3-code` | T3 opens. After its first launch, `t3 --version` works |

   Then make the Bash startup files carry Homebrew's PATH: `~/.bash_profile` runs `eval "$(/opt/homebrew/bin/brew shellenv)"` (`/usr/local/bin/brew` on Intel) and then sources `~/.bashrc`.

2. **Create the workspace.** The chosen folder (`HOME_REPO`) must be new or empty. If it isn't, ask for another name.
   - Copy everything in `SEED/home/`, hidden files included: `cp -R SEED/home/. HOME_REPO`.
   - In every file there, replace `{Name}`, `{Language}` and `{Workspace}` (the folder's full path) with the answers from round 1.
   - Run `git init` and set a repository-local `user.name` (their name) and `user.email` (`home@localhost`).
   - Move the record into `HOME_REPO/Handbook/setup-<date>.md` with `Status: in progress` at the top.
   - Commit: "Start the workspace".
3. **Let T3's Welcome page finish.** It installs and checks a provider, offers the phone step (skip it for now; step 5 does it), and imports existing projects and chats. T3 imports Claude Code, Codex and Pi sessions from the last 30 days, without attachments. Say so: chats from other apps aren't imported.

   Sign in to the default provider there. Add any other provider they pay for from T3's model picker, using its official page:

| Provider | Official page |
|---|---|
| Claude Code | https://code.claude.com/docs |
| Codex | https://developers.openai.com/codex |
| Antigravity | https://antigravity.google |
| OpenCode | https://opencode.ai |
| Pi | https://github.com/badlogic/pi-mono |

   Don't add OpenRouter or any pay-per-use API key unless they ask. If they do, set a spending limit on the provider's site first.

4. **Move into T3.** Run `t3 project add HOME_REPO --title Home`. Then run:

   `t3 thread start HOME_REPO "Continue the computer setup: read ~/seed-setup/SETUP.md from step 3, and the record in Handbook/."`

   Give it the title "Setup", and tell them: "Open T3, go to Home, then Setup. I'll carry on there." If you are already a T3 thread in the Home project, just continue.

**Check:** T3 shows the Home project and the Setup chat; the default provider answers a one-line message there; `git -C HOME_REPO log` shows the first commit.

## 3. Tools and sign-ins

Install all of these now, even ones they won't use for weeks. Skip only what round 1 ruled out, and the rows marked **Mac** on any other computer. Then do the sign-ins as one batch.

| Tool | Its job | Official page | Check |
|---|---|---|---|
| gwscli | Gmail, Calendar, Drive, Docs, Sheets: Google's own command line, which agents must use for Google from 1 February 2027 | https://developers.google.com/workspace/guides/workspace-cli | `gwscli version` |
| wacli | WhatsApp search, read, send | https://github.com/openclaw/wacli | `wacli --version` |
| remindctl (**Mac**) | Apple Reminders | https://github.com/openclaw/remindctl | `remindctl status` shows access granted |
| memo (**Mac**) | Apple Notes | https://github.com/antoniorodr/memo | `memo notes` lists their notes |
| imsg (**Mac**) | Messages (iMessage and SMS) | https://github.com/openclaw/imsg | `imsg chats --limit 1 --json` returns a chat |
| Ardia + its Command Line plugin | a second browser agents can drive, for sites T3's browser can't handle | https://ardia.dev | `ardia --version`; reading `https://example.com` in a background tab returns "Example Domain" |
| CUA driver | agents can operate desktop apps | https://cua.ai/docs/cua-driver | it lists the open windows |
| tldraw office | a whiteboard for diagrams, plans and sketches, which agents can draw on | https://office.tldraw.com | it opens, and its agent skill appears in a new chat's skill list |
| Tailscale | private network between their devices | https://tailscale.com/download | `tailscale status` shows this computer |
| FluidVoice | dictation in every app, on this computer | https://www.fluidvoice.com | holding **fn** and speaking types text into a note |

Sign-ins and permissions, in this order:

1. **Google, with gwscli.**
   - Follow its guide: a Personal-mode **Desktop** client in Google Cloud, with "Use this client for an AI-powered agent" left on. This is one Google page with no consent-screen setup.
   - Run `gwscli auth setup`, then `gwscli auth login --bundle=readonly`.
   - Add `export GWSCLI_TELEMETRY_ENABLED=0` to `~/.bashrc`.
   - Once gwscli has stored the downloaded client file, delete it from Downloads (setup created it, and it's a key).
   - Check: gwscli lists today's calendar events and one recent email subject.
   - Agents start with read-only access, enforced by Google. When a task needs to change something (a draft, a Drive tidy), the agent asks first, then signs in again with the bundle that task needs (`gwscli auth --help`).
   - **Their provider's own Google connector, too.** If the default provider offers one, connect it as well, because it's one click and works inside that provider. For example: Claude's Gmail, Calendar and Drive connectors in claude.ai settings, ChatGPT's Gmail and Drive apps for Codex, or Antigravity's Google plugins. gwscli stays the route every provider shares, including Pi.
2. **WhatsApp, with wacli** (if round 1 said yes).
   - On the phone: WhatsApp → Linked devices → Link a device, then scan the QR code wacli shows. Wait for the first sync.
   - Keep the copy current with a LaunchAgent: `~/Library/LaunchAgents/local.wacli-sync.plist` runs `wacli sync --follow` at login with `WACLI_READONLY=0` for that process only.
   - Add `export WACLI_READONLY=1` to `~/.bashrc`, so agents read by default and send only with `WACLI_READONLY=0` after a yes.
   - Check: `launchctl list | grep wacli-sync`, and `wacli --json chats list --limit 1`.
3. **T3 becomes the browser.**
   - In System Settings → Desktop & Dock → Default web browser, choose **T3 Code**. Links now open in T3's Browser panel.
   - Ask them to quit their old browser. Then, in T3 Settings → Browser → Browser profiles → **Add profile** → **Import from**, import that browser's profile and approve any keychain prompt. Safari needs Full Disk Access for T3 during the import: grant it, reopen T3 if macOS asks, and revoke it afterwards (unless step 3.9 keeps it).
   - Turn on Settings → Browser → **Agent browser access**.
   - Some sites ask for one more sign-in after an import. Do those now, together.
   - Check: an agent opens a site they're signed in to (their webmail, for example) in T3's Browser panel and sees them signed in.
4. **Ardia:** import the same old browser profile, and install the Command Line plugin from Ardia's settings. It isn't the default; it's there for sites and tasks T3's browser can't handle.
5. **CUA driver:** grant Accessibility and Screen Recording in System Settings → Privacy & Security when macOS asks.
6. **Tailscale:** sign in. In the Tailscale admin console (DNS page), turn on MagicDNS and HTTPS certificates. T3 needs both for its private phone route.
7. **FluidVoice:** grant Microphone and Accessibility, download the default on-device model, and set the dictation key to **fn** (hold to talk). In System Settings → Keyboard, set "Press 🌐 key to" → **Do Nothing**, so fn doesn't also open emoji or Apple's dictation.
8. **tldraw office:** open it once and accept its offer to install its agent skills, if it makes one.
9. **Reminders, Notes, Messages (Mac only):**
   - Run `remindctl authorize`, and run `memo notes` once so macOS asks for Automation access to Notes.
   - `imsg` reads the Messages database, which needs **Full Disk Access** for T3, meaning T3 can read every file. Ask about this on its own, and recommend yes only if they use iMessage often. Without it, leave `imsg` installed and unused, and say so in the Handbook.
10. **Privacy:** open the default provider's privacy or data-controls page and turn off "use my data to improve models", if they agree (recommend yes).

**Check:** every tool's check in the table passes. Write the results into the setup record.

## 4. Move in

1. **One set of house rules for every provider.**
   - If any of the global instruction files from step 1 already has content, move it into `HOME_REPO/Archive/before-setup/`, keeping its path, for example `Archive/before-setup/.codex/AGENTS.md`.
   - Fold anything worth keeping into `HOME_REPO/Agents/AGENTS.md` under a heading "Kept from before", and show them the result.
   - Then symlink each of these to `HOME_REPO/Agents/AGENTS.md`, creating parent folders as needed:
     - `~/.claude/CLAUDE.md`
     - `~/.codex/AGENTS.md`
     - `~/.config/opencode/AGENTS.md`
     - `~/.gemini/AGENTS.md`
     - `~/.pi/agent/AGENTS.md`

   Check: each link resolves, and a new chat on the default provider can quote the first heading of the rules.
2. **One set of skills.** For each folder in `HOME_REPO/Agents/skills/`, symlink it into `~/.claude/skills/`, `~/.agents/skills/` and `~/.gemini/config/skills/`. Leave other skills already in those folders untouched. You may need T3's "Restart agent session". Check: a new chat lists these skills:
   - `guide`
   - `catch-me-up`
   - `show-it`
   - `interview-me`
3. **Tools are reachable from T3.** T3 starts agents from its own environment, so check from a new T3 chat, not from Terminal:
   - `command -v gwscli wacli ardia python3` finds each tool (on a Mac, also `remindctl memo imsg`)
   - `echo $WACLI_READONLY` prints `1`

   If not, add the folders to T3's provider environment (Settings → Providers → the provider → Environment) and check again.
4. **Their projects.** Register each project folder from step 1 in T3, where it is (`t3 project add <path>`). Skip any that the Welcome import already added. Don't add or change files inside them.
5. **T3 settings.** These names are as of T3 0.1.18. If one has moved, search Settings for it. Where a T3 tool exists, use it. Otherwise guide them through Settings with the exact path.

| Setting | Value |
|---|---|
| Settings → Threads → New threads → Permissions | **Auto**. Providers without Auto fall back to Supervised |
| Settings → Threads | auto-settle on |
| Settings → General | Working section on |
| Notifications | only when a thread needs them |
| Settings → Voice → Transcribe with | this computer, with a downloaded model; **Clean up transcripts** off |
| Appearance | their choice of light, dark or system (`t3_theme_set`) |
| macOS Login Items | T3 Code opens at login |
| Staying awake (paste) | `sudo pmset -c sleep 0`, so on the charger the computer doesn't sleep. Tell them the phone and the intro need the computer on with the lid open |

6. **The Board button.** `HOME_REPO/t3.json` defines a **Board** action that runs `python3 Board/board.py` and opens it in T3's Browser panel. Check: run Board from the Home project's actions; the board opens in the Browser panel and shows four columns.
7. **Commit:** "Set up rules, skills and T3".

## 5. Phone

1. Install **T3 Code** from the App Store or Google Play.
   - On the computer, turn on Settings → Sharing & access → **T3 Connect** and sign in. Sign in to the same account on the phone.
   - Turn on **Require approval for new devices**, then approve the phone.
2. Install **Tailscale** on the phone and sign in to the same account. On the computer, turn on Settings → Sharing & access → **Tailscale HTTPS**. T3 then prefers this private route when it can reach it.
3. **Notifications.**
   - On the computer, turn on **Publish agent activity**.
   - On the phone, turn on **Device Notifications** in T3's settings and allow them when the phone asks.
   - Set them to only fire when a thread needs them.
4. **Only if they said yes to SSH:** turn on System Settings → General → Sharing → Remote Login, for their user only. Install an SSH app on the phone (for example Termius) and connect to the computer's Tailscale name.

**Check:**
- From the phone, send "hello" to a new chat in Home and see the reply.
- From the computer, start a chat that asks them a yes-or-no question. The phone shows a notification for it.

## 6. Clean up the old apps

For each agent app they chose in round 1:

1. **Say what happens to its chats.** Claude Code, Codex and Pi sessions from the last 30 days are in T3. Chats from the Claude, ChatGPT and Gemini apps live in those online accounts and stay there. Chats in Cursor, Windsurf, Antigravity, OpenCode or Copilot stay inside that app. If they want those, export them first, using the app's own export.
2. **Make sure T3 still has what it needs.** If the app is also where a command-line tool came from, such as `codex` or `claude`, install the tool separately first and check that `command -v <tool>` works.
3. Quit the app and remove it from System Settings → General → Login Items.
4. **Uninstall only after a yes for that app.** Move it to the Trash; don't empty the Trash, so it can still be put back. Leave its settings and data folders alone.

**Check:** none of the chosen apps is running or opens at login, and T3's providers are still ready.

## 7. Check and write it down

1. Run every check from steps 2 to 6 again and note each result in the setup record.
2. Fill in `HOME_REPO/Handbook/README.md`. For every tool installed, record:
   - what it's for and how to start using it
   - how it was installed
   - how to check it works
   - how to fix it
   - how to remove it.

   Record accounts by where they're signed in, never by password. Add where things live: the workspace, projects, Files, the phone, Tailscale, the wacli LaunchAgent.
3. Commit: "Record the setup".

**Check:** the Handbook names every tool from step 3 with a working check, and `git status` is clean.

## 8. Hand over

1. **The Intro chat and its schedule.** Run:

   `t3 thread start HOME_REPO "Use the guide skill, intro set-up step. The daily time is <time from round 1>."`

   Title it "Intro". That chat creates its own schedule, bound to itself (the guide skill says how), and writes the schedule's id at the top of `Handbook/intro.md`. Check: Settings → Scheduled tasks shows "Intro", with its next run, posting to the Intro chat.
2. **The Welcome chat.** Run `t3 thread start HOME_REPO "Use the guide skill, welcome step."` with the title "Welcome".
3. **Leave nothing of Seed.**
   - If T3 registered `~/seed-setup` as a project, remove it (`t3 project remove`).
   - Set the record's status line to `Status: done`, and commit.
   - Delete `~/seed-setup`.
   - Check: `grep -ril seed HOME_REPO --exclude-dir=.git` lists nothing outside `Handbook/setup-*.md`, and no T3 project points at `~/seed-setup`.
4. **The last message in this chat:**
   - what's set up, in five lines or fewer
   - where things are (the Home project, the Board button, Help.html)
   - one next step: "Open the Welcome chat."

   Then settle this Setup chat.

**Check:** the Welcome and Intro chats exist; the Intro schedule shows its next run; `~/seed-setup` is gone; the workspace's `git status` is clean.
