# Seed setup

You are an AI agent. The person you work for asked you to set up their computer from this repository. Follow this file from the top, once, until step 8 passes. Then this copy of Seed is deleted and nothing named Seed remains. Everything you leave behind is theirs, and from then on you, their agent, are their support.

## How to run this

- **The setup choices are already made.** Don't offer alternatives unless a step can't work on this computer.
- **Stay out of their work.** Don't move, rename or reorganise their existing projects or files. Register projects where they are.
- **Ask in rounds.** When you need decisions, ask every question you can ask now in one message. Number each question, give your recommendation, and word it so that "yes" accepts the recommendation. Then wait for the answers.
- **They do only what you can't:** sign-ins, codes, QR scans, permission dialogs, passwords. For each one, say exactly what to click and why, one step at a time.
- **Never put a secret in the chat.** Inside T3, use `/secret` or the secret card. Elsewhere, let the tool ask for it in its own prompt or browser window.
- **Follow today's official instructions.** Each tool below names its official page. Read it and do what it says now, because install commands change. Prefer Homebrew where the page offers it.
- **Prove every step.** A step is done when its check passes, not when a command exits.
- **Keep a record as you go** in `Handbook/setup-YYYY-MM-DD.md`: what you did, what you checked, and what failed and how you fixed it. If that file exists when you start, you are resuming. Read it and skip what's done.
- **Get a specific yes before anything that can't be undone:** removing an app, deleting a file, sending a message.
- **Tested platform: macOS.** On Windows or Linux, say so before step 2, list what differs (README, "Mac first"), and ask whether to continue.

If you aren't reading this from a local copy, clone the repository to a temporary folder first, for example `$TMPDIR/seed`. Below, this copy is called `SEED`.

## 1. Look, then plan

Read only. Change nothing. Find out:

- the OS and version, the chip, free disk space, and whether Homebrew, Git, Node and Python are installed
- which AI agent apps and command-line tools are installed and which are running: Claude, ChatGPT, Codex, Cursor, Windsurf, Antigravity, Copilot, OpenCode, Pi and similar. Note their memory use and whether they start at login.
- existing global agent instructions (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.config/opencode/AGENTS.md`, `~/.gemini/AGENTS.md`, `~/.pi/agent/AGENTS.md`) and skills folders (`~/.claude/skills`, `~/.agents/skills`, `~/.gemini/config/skills`)
- where their projects are (folders with `.git`, or recent work folders)
- their current default browser, and which browsers hold their sign-ins
- whether they use Apple Notes, Reminders and Messages, and roughly how much
- whether T3 Code is already installed.

Then show the plan:

- **Inside T3:** as a page, using `html_preview` and then `html_render`.
- **Elsewhere:** as a short message.

The plan covers what will be installed (steps 2–3), what will change (steps 4–5), what will be quit or removed (step 6), that it takes about 90 minutes, and which sign-ins they'll do. Then ask round 1:

1. What should agents call you, and in which language? (Recommend: the name on the computer account, and the language they wrote in.)
2. Workspace folder. (Recommend `~/Workspace`.)
3. Default provider: the plan they already pay for. If there are several, the one they use most. The others are set up too.
4. Which agent apps to quit and take out of startup. (Recommend: every separate agent app found. Uninstalling is a separate yes in step 6.)
5. Phone: iPhone or Android, and set it up now? (Recommend yes.)
6. A terminal on the phone over SSH? (Recommend no, unless they want one.)
7. What time should the short daily intro come? (Recommend 09:00.)
8. Back up the workspace to a private GitHub repository? (Recommend no for now. It can be added later.)

**Check:** every question has an answer, and they said yes to the plan.

## 2. Workspace, foundation, then move into T3

1. **Create the workspace.** Copy everything in `SEED/home/`, hidden files included (`cp -R SEED/home/. HOME_REPO`), to the chosen folder; call it `HOME_REPO`. In every file there, replace `{Name}`, `{Language}` and `{Workspace}` (the folder's full path) with the answers from round 1. Run `git init` there and set a repository-local `user.name` (their name) and `user.email` (`home@localhost`, unless they give one). Commit: "Start the workspace". Start the setup record.
2. **Install the foundation:**

| What | Official page | Check |
|---|---|---|
| Homebrew | https://brew.sh | `brew --version` |
| Git | https://git-scm.com (or `brew install git`) | `git --version` |
| Node.js, LTS | https://nodejs.org (or `brew install node`) | `node --version` is 22 or newer |
| Python 3 | https://www.python.org (or `brew install python`) | `python3 --version` is 3.10 or newer |
| Bash, current, as the login shell | `brew install bash`; add its path (`$(brew --prefix)/bin/bash`) to `/etc/shells` (they type their password), then `chsh -s` to it | a new terminal's `echo $SHELL` ends in the Homebrew bash, and `bash --version` is 5 or newer |
| T3 Code desktop | https://t3.codes (Homebrew: `brew install --cask t3-code`) | T3 opens. After its first launch, `t3 --version` works |

3. **Let T3's Welcome page finish.** It installs and checks a provider, offers the phone step (skip it for now; step 5 does it), and imports existing projects and chats. Sign in to the default provider there. Add any other provider they pay for from T3's model picker, using its official page:

| Provider | Official page |
|---|---|
| Claude Code | https://code.claude.com/docs |
| Codex | https://developers.openai.com/codex |
| Antigravity | https://antigravity.google |
| OpenCode | https://opencode.ai |
| Pi | https://github.com/badlogic/pi-mono |

   Don't add OpenRouter or any pay-per-use API key unless they ask. If they do, set a spending limit on the provider's site first.

4. **Move into T3.** Run `t3 project add HOME_REPO --title Home`. Then run:

   `t3 thread start HOME_REPO "Continue the computer setup: read SEED/SETUP.md (SEED is <the absolute path>) from step 3, and the record in Handbook/."`

   Give it the title "Setup", and tell them: "Open T3, go to Home, then Setup. I'll carry on there." If you are already a T3 thread in the Home project, just continue.

**Check:** T3 shows the Home project and the Setup chat; the default provider answers a one-line message there; their old chats appear in T3.

## 3. Tools and sign-ins

Install all of these now, even ones they won't use for weeks. Then do the sign-ins as one batch.

| Tool | Its job | Official page | Check |
|---|---|---|---|
| gog | Gmail, Calendar, Drive, Docs, Sheets | https://github.com/openclaw/gogcli | `gog --version` |
| wacli | WhatsApp search, read, send | https://github.com/openclaw/wacli | `wacli --version` |
| Ardia + its Command Line plugin | a second browser agents can drive, for sites T3's browser can't handle | https://ardia.dev | `ardia --version`; reading `https://example.com` in a background tab returns "Example Domain" |
| tldraw office | a whiteboard for diagrams, plans and sketches, which agents can draw on | https://office.tldraw.com | it opens, and its agent skill appears in a new chat's skill list |
| remindctl | Apple Reminders | https://github.com/openclaw/remindctl | `remindctl status` shows access granted |
| memo | Apple Notes | https://github.com/antoniorodr/memo | `memo notes` lists their notes |
| imsg | Messages (iMessage and SMS) | https://github.com/openclaw/imsg | `imsg chats --limit 1 --json` returns a chat |
| CUA driver | agents can operate desktop apps | https://cua.ai/docs/cua-driver | it lists the open windows |
| Tailscale | private network between their devices | https://tailscale.com/download | `tailscale status` shows this computer |
| FluidVoice | dictation in every app, on this computer | https://www.fluidvoice.com | holding **fn** and speaking types text into a note |

Sign-ins and permissions, in this order:

1. **Google, with gog.** Follow gog's quickstart, "Personal mode" (`gog auth setup <their address> --personal --open-console`). They choose their account on one Google page, create the Desktop client and download a file. You pass that file to gog, and they approve access in the browser. Personal mode avoids the weekly sign-out that "Testing" apps get. Check: `gog gmail search 'newer_than:7d' --max 1` and `gog calendar events --today` both return.
2. **WhatsApp, with wacli.** On the phone: WhatsApp → Linked devices → Link a device, then scan the QR code wacli shows. Wait for the first sync. Add `export WACLI_READONLY=1` to `~/.bashrc`, and make `~/.bash_profile` source `~/.bashrc`. Agents then read by default and send only with `WACLI_READONLY=0` after a yes. Also check from a T3 chat that `echo $WACLI_READONLY` prints `1`; T3 starts agents from its own environment. Check: `wacli --json chats list --limit 1`.
3. **T3 becomes the browser.**
   - In System Settings → Desktop & Dock → Default web browser, choose **T3 Code**. Links now open in T3's Browser panel.
   - Ask them to quit their old browser. Then, in T3 Settings → Browser → Browser profiles → **Add profile** → **Import from**, import that browser's profile and approve any keychain prompt. Safari needs Full Disk Access for T3 during the import: grant it, reopen T3 if macOS asks, and revoke it afterwards.
   - Turn on Settings → Browser → **Agent browser access**.
   - Some sites ask for one more sign-in after an import. Do those now, together.
   - Check: an agent opens a site they're signed in to (their webmail, for example) in T3's Browser panel and sees them signed in.
4. **Ardia:** import the same old browser profile, and install the Command Line plugin from Ardia's settings. It isn't the default; it's there for sites and tasks T3's browser can't handle.
5. **CUA driver:** grant Accessibility and Screen Recording in System Settings → Privacy & Security when macOS asks.
6. **Tailscale:** sign in. In the Tailscale admin console (DNS page), turn on MagicDNS and HTTPS certificates. T3 needs both for its private phone route.
7. **FluidVoice:** grant Microphone and Accessibility, download the default on-device model, and set the dictation key to **fn** (hold to talk).
8. **tldraw office:** open it once and accept its offer to install its agent skills, if it makes one.
9. **Reminders, Notes, Messages:** run each tool's check once, so macOS asks for access: Reminders for `remindctl` (`remindctl authorize`), and Automation for Notes for `memo`. `imsg` reads the Messages database, which needs **Full Disk Access** for T3, meaning T3 can read every file. Ask about this on its own, with a recommendation of yes only if they use iMessage often. Without it, leave `imsg` installed and unused, and write that into the Handbook.
10. **Privacy:** open the default provider's privacy or data-controls page and turn off "use my data to improve models", if they agree (recommend yes). Tell them in one sentence why: everything an agent reads goes to that provider.

**Check:** every tool's check in the table passes. Write the results into the setup record.

## 4. Move in

1. **One set of house rules for every provider.** If any of the global instruction files from step 1 already has content, move that file to `HOME_REPO/Archive/before-setup/`. Fold anything worth keeping into `HOME_REPO/Agents/AGENTS.md` under a heading "Kept from before", and show them the result. Then symlink each of these to `HOME_REPO/Agents/AGENTS.md`:
   - `~/.claude/CLAUDE.md`
   - `~/.codex/AGENTS.md`
   - `~/.config/opencode/AGENTS.md`
   - `~/.gemini/AGENTS.md`
   - Pi's global file (check Pi's docs for the path; it is probably `~/.pi/agent/AGENTS.md`).

   Create parent folders as needed. Check: each link resolves, and a new chat on the default provider can quote the first heading of the rules.
2. **One set of skills.** For each folder in `HOME_REPO/Agents/skills/`, symlink it into `~/.claude/skills/`, `~/.agents/skills/` and `~/.gemini/config/skills/`. Leave other skills already in those folders untouched. Check: a new chat lists `guide`, `catch-me-up`, `show-it` and `interview-me` among its skills. You may need T3's "Restart agent session".
3. **Google for every agent.** Add an MCP server named `gog` that runs `gog mcp`, environment-wide. Use T3's `t3_mcp_server_update` tool, or Settings → Tools → Add server. Keep gog's MCP read-only, which is its default (confirm with `gog mcp --help`). T3 passes it to every provider except Pi, which uses the `gog` command directly. Check: a new chat can list today's calendar events through it.
4. **Their projects.** Register each project folder from step 1 in T3, where it is (`t3 project add <path>`). Skip any that the Welcome import already added. Don't add or change files inside them.
5. **T3 settings.** These names are as of T3 0.1.18. If one has moved, search Settings for it. Where a T3 tool exists, use it. Otherwise guide them through Settings with the exact path.

| Setting | Value |
|---|---|
| Settings → Threads → New threads → Permissions | **Auto**. Providers without Auto fall back to Supervised |
| Notifications | only when a thread needs them, on desktop and phone |
| Settings → General | Working section on, auto-settle on |
| Settings → Voice → Transcribe with | this computer, with a downloaded model; **Clean up transcripts** off |
| Appearance | their choice of light, dark or system (`t3_theme_set`) |
| macOS Login Items | T3 Code opens at login |
| Staying awake | on the charger the computer doesn't sleep (`sudo pmset -c sleep 0`; they type their password). Tell them the phone and the intro need the computer on with the lid open |

6. **The Board button.** `HOME_REPO/t3.json` defines a **Board** action that runs `python3 Board/board.py` and opens it in T3's Browser panel. Check: run Board from the Home project's actions; the board opens in the Browser panel and shows four columns.
7. **Commit:** "Set up rules, skills and T3".

## 5. Phone

1. Install **T3 Code** from the App Store or Google Play. On the computer, turn on Settings → Sharing & access → **T3 Connect** and sign in. Sign in to the same account on the phone. Turn on **Require approval for new devices**, then approve the phone.
2. Install **Tailscale** on the phone and sign in to the same account. On the computer, turn on Settings → Sharing & access → **Tailscale HTTPS**. T3 then prefers this private route when it can reach it.
3. Turn on phone notifications for T3 (only when a thread needs them).
4. **Only if they said yes to SSH:** turn on System Settings → General → Sharing → Remote Login, for their user only. Install an SSH app on the phone (for example Termius) and connect to the computer's Tailscale name.

**Check:** from the phone, send "hello" to a new chat in Home, and see the reply. A test needs-you message reaches the phone as a notification.

## 6. Clean up the old apps

For each agent app they chose in round 1:

1. **Make sure nothing is lost.** Its local chats should show in T3 (the Welcome import). Chats from the Claude, ChatGPT and Gemini apps live in their online accounts and stay there. Say so.
2. **Make sure T3 still has what it needs.** If the app is also where a command-line tool came from, such as `codex` or `claude`, install the tool separately first and check that `command -v <tool>` works.
3. Quit the app and remove it from System Settings → General → Login Items.
4. **Uninstall only after a yes for that app.** Move it to the Trash; don't empty the Trash, so it can still be put back. Leave its settings and data folders alone.

**Check:** none of the chosen apps is running or opens at login, and T3's providers are still ready.

## 7. Check and write it down

1. Run every check from steps 2 to 6 again and note each result in the setup record.
2. Fill in `HOME_REPO/Handbook/README.md`. For every tool installed, record what it's for, how to start using it, how it was installed, how to check it works, how to fix it, and how to remove it. Record accounts by where they're signed in, never by password. Add where things live: workspace, projects, Files, the phone, Tailscale.
3. Commit: "Record the setup".

**Check:** the Handbook names every tool from step 3 with a working check, and `git status` is clean.

## 8. Hand over

1. **The intro schedule.** Create one scheduled task in the Home project with `schedule_task`:
   - title "Intro"
   - daily at the time from round 1
   - `freshSession: true`, so every run shares one thread
   - prompt: "Use the guide skill, intro step."

   Write its id at the top of `HOME_REPO/Handbook/intro.md`. It deletes itself when the intro list is done.
2. **The Welcome chat.** Run `t3 thread start HOME_REPO "Use the guide skill, welcome step."` with the title "Welcome".
3. **Remove Seed.** Delete `SEED`, the temporary copy, and anything else you created in it. Don't delete anything you didn't create. Commit the final setup record.
4. **The last message in this chat:**
   - what's set up, in five lines or fewer
   - where things are (the Home project, the Board button, Help.html)
   - one next step: "Open the Welcome chat."

   Then settle this Setup chat.

**Check:** the Welcome chat exists and has started; the Intro schedule shows its next run; `SEED` is gone; the workspace's `git status` is clean.
