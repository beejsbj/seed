# Seed setup

You are an AI agent. The person you work for asked you to set up their computer from this repository. Follow this file from the top, once, until step 9 passes. At the end this copy of Seed is deleted and nothing named Seed remains. Everything you leave behind is theirs, and from then on you, their agent, are their support.

## First: are you inside T3?

Setup runs inside T3 Code, where every provider gets T3's tools: pages in the chat, schedules, threads, subagents and the browser.

- **You're a T3 chat:** go on to "Split of work".
- **You're an agent in another app that can run commands** (Claude Code, Codex, Gemini CLI, OpenCode, Cursor, Antigravity, or similar):
  1. Download Seed (below).
  2. Run `bash ~/seed-setup/seed.sh bootstrap`. It installs T3 Code with Homebrew, opens it, and puts the first message on the clipboard.
     - If Homebrew is missing, it prints a `NEEDS-PERSON` line for them to paste into Terminal.
     - If your app sandboxes commands or blocks the network (Codex's default sandbox does), ask them to approve these commands, or to allow full access for this setup.
  3. Tell them the steps it prints: sign in to their AI plan on T3's Welcome page, start a new chat with no project, paste, press Return.
  4. Then **stop**. Don't run any other step. The new T3 chat does everything from step 1, and it finds `~/seed-setup` already there.
- **You can't run commands** (a chat app such as ChatGPT, Claude or Gemini): tell them to open the Terminal app and paste `curl -fsSL https://raw.githubusercontent.com/beejsbj/seed/main/start.sh | bash`, or to install T3 Code from https://t3.codes/download. Then they start a chat in T3 and say "Set me up from https://github.com/beejsbj/seed".

## You are the orchestrator

The T3 chat that runs setup keeps the plan, the record and the conversation. Hand bounded jobs to subagents (your provider's own subagents, or T3's `delegate_task`), so the setup moves in parallel while you talk with the person.

- **The install lane.** One subagent at a time runs `seed.sh` install commands (`agent-tools`, `foundation`, `tools`) in order, and reports their `PASS`/`FAIL` lines back. Homebrew can't run twice at once, so never start two of these together.
- **The screen-and-person lane is yours:** the questions, every yes, the sign-ins, the permission prompts, and anything done through the CUA driver or Ardia. Only one agent uses the screen at a time.
- **Good subagent jobs:** an install command; drafting `Handbook/README.md` from the record and `seed.sh check` output; registering projects and applying T3 settings through T3's tools; re-running checks.
- **Never delegate:** asking the person, accepting a yes, anything irreversible, or using the screen while you are.
- Give each subagent the exact command or file, what to report, and "change nothing else". Then write its result into the record yourself.
- If your provider has no subagents, run the lanes one after the other. Setup still works, it just takes longer.

## Split of work

`seed.sh` does the mechanical work: installs, files, links, checks. You do the conversation, the decisions, and anything that needs judgment. Run `seed.sh` commands as written, and don't redo by hand what one of them does. Its output lines mean:

- `PASS`: done.
- `FAIL`: not done. Fix it, or ask the person.
- `NEEDS-PERSON`: give them that exact line to paste into the Terminal app.
- `ARCHIVED`: an old file was moved; see the step.
- `STOP`: read the reason, and don't go on until it's resolved.

**Do the clicking yourself.** From step 2, you have the CUA driver for desktop apps and Ardia for websites, both signed in and permitted. Use them to click through System Settings, T3's Settings and web consoles instead of making the person do it. Whatever `seed.sh` refuses, or the rules below forbid, is theirs.

**Never click these for them.** Show them, explain, and wait:
- a password or passcode
- a macOS privacy or permission prompt
- a consent screen, such as Google's "Allow"
- a payment
- anything that can't be undone.

## How to run this

- **The setup choices are already made.** Don't offer alternatives unless a step can't work on this computer.
- **Stay out of their work.** Don't move, rename or reorganise their existing projects or files. Register projects where they are.
- **Ask in rounds.** Put every question you can ask now in one message. Number each one, give your recommendation, and word it so that "yes" accepts it. Then wait.
- **Passwords.** Lines that ask for the computer's password can't take it from your shell. Give them the exact line to paste into Terminal, wait until they say it's done, then check.
- **Never put a secret in the chat.** Inside T3, use `/secret` or the private request card. Elsewhere, let the tool ask in its own prompt or browser window.
- **Prove every step.** A step is done when its check passes, not when a command exits.
- **Get a specific yes before anything that can't be undone:** removing an app, deleting a file, sending a message.
- **Tested platform: macOS.** `seed.sh` runs only on a Mac. On Windows or Linux, say so before anything else, list what differs (README, "Mac first"), and ask whether to continue by hand.

### Where Seed lives during setup, and how to resume

Seed lives in `~/seed-setup` until step 9 deletes it, and only there. Where this file says `SEED`, type `~/seed-setup`. If you already cloned it somewhere else, move that copy to `~/seed-setup`. `look` and `finish` flag stray copies. Before the plan is agreed, the only changes are downloading Seed and turning on voice. If it isn't there yet:

```
if [ -e ~/seed-setup ] && [ ! -f ~/seed-setup/.setup-copy ]; then echo "STOP: ~/seed-setup exists and isn't a setup copy"; else mkdir -p ~/seed-setup && curl -fsSL https://github.com/beejsbj/seed/archive/refs/heads/main.tar.gz | tar -xz -C ~/seed-setup --strip-components=1 && touch ~/seed-setup/.setup-copy; fi
```

If it prints `STOP`, a folder of theirs already has that name: ask them before doing anything with it.

Keep the record in `SEED/progress.md` until the workspace exists, then in `<workspace>/Handbook/setup-<date>.md`, and leave a line in `SEED/progress.md` saying where it moved. Record the round-1 answers, each step done with its check, and what failed and how you fixed it. Keep their private details out of it: no email addresses, phone numbers, message or email contents, family members' names, or passwords. "Gmail signed in" is enough.

**You are resuming** if `SEED/progress.md` exists, or a `Handbook/setup-*.md` says `Status: in progress`. Read it, skip what's done, and carry on. Setup runs once. If a workspace from an earlier, finished setup exists, stop and ask; never overwrite it.

## 1. Look, then plan

**Voice, before anything else.** The person should be able to talk instead of type for the whole setup.
- T3's own microphone is in the message box (or ⌘⇧D). If it isn't ready, they open Settings → Voice → **Transcribe with** and choose this computer. On macOS 26 or later that's Apple Speech, with nothing to download. On earlier versions they download the suggested model there, which takes a minute. They also turn **Clean up transcripts** off. Then they hold the microphone, speak, and send.

FluidVoice (step 2) adds dictation in every other app.

Run `bash SEED/seed.sh look`. It reads and changes nothing, but macOS may ask a few questions while it looks. Whether T3 may control "System Events" (`look` reads the login items), and whether it may see Desktop, Documents or Downloads (it looks for projects). Those prompts are theirs: they click OK. `look` also says which tools this Mac can run: Ardia needs Apple silicon and macOS 14, and FluidVoice needs macOS 15. `seed.sh` skips the others and says so. Ask them only what it can't see:
- their default browser, and where they're signed in
- how much they use WhatsApp, Notes, Reminders and Messages
- their phone
- when the computer is usually on.

Then show the plan:
- **Inside T3:** as a page, with `html_preview` and then `html_render`.
- **Elsewhere:** as a short message.

The plan covers:
- what will be installed: voice and the agent's tools first, then the rest
- what will change, including that their login shell becomes Bash, so zsh settings stop applying in new Terminal windows
- that the agent will click through settings for them once it has its tools
- that agents run routine actions without asking (T3's Auto mode) but still ask before anything outward or permanent
- that on the charger the computer won't sleep, so the phone and the daily intro work
- that they'll quit their old browser for a moment, for the import
- that T3's phone notifications send chat titles through T3's relay service
- that turning on Tailscale's HTTPS certificates publishes the computer's Tailscale name in public certificate logs, permanently. That's harmless for most people, but they should know.
- what will be quit or removed
- about 90 minutes, and the sign-ins they'll do.

Say plainly:
- Agents will use the websites they're signed in to, as them, after the browser import. That includes their bank unless they sign out of it first. Agents still ask before paying, submitting or sending.
- Anything an agent reads goes to their AI provider.

Round 1:

1. What should agents call you, and in which language? (Recommend: the name on the computer account, and the language they wrote or spoke in.)
2. Workspace folder. It must be new or empty. (Recommend `~/Workspace`; if that exists with files in it, `~/Home-Workspace`.)
3. Default provider: the plan they already pay for. If there are several, the one they use most.
4. Which agent apps to quit and take out of startup. (Recommend: every separate agent app `look` found. Removing each one is a separate yes in step 7.)
5. Link WhatsApp? wacli isn't an official WhatsApp app, so there's a small risk to the account. (Recommend yes if they use WhatsApp often, no if rarely.)
6. Sign out of the bank, and anything else sensitive, in the old browser before the import? (Recommend yes. They sign in again in T3 when they need it.)
7. Let T3 read Messages? This needs Full Disk Access for T3, meaning T3 can read every file. (Recommend yes only if they use iMessage daily.)
8. Phone: iPhone or Android, and set it up now? (Recommend yes.)
9. A terminal on the phone over SSH? (Recommend no, unless they want one.)
10. What time should the short daily intro come? It must be a time the computer is usually on and open. (Recommend 10:00.)
11. Light, dark, or follow the system? (Recommend system.)
12. Turn off "use my data to improve models" at the provider? (Recommend yes.)

**Check:** every question has an answer, they said yes to the plan, and the answers are in `SEED/progress.md`.

## 2. Voice and the agent's tools, first

1. **Homebrew.** Run `bash SEED/seed.sh voice`.
   - If Homebrew is missing, it prints a `NEEDS-PERSON` line. They paste it into Terminal and type their Mac password.
   - If a "Command Line Developer Tools" window opens, they click Install and wait. This can take 10–30 minutes, so use the wait to explain what comes next.
   - Then run `voice` again.
2. **FluidVoice, for dictation outside T3.** T3's own microphone stays the main way to talk to agents. They grant Microphone and Accessibility. Then:
   - download the default on-device model
   - set the dictation key to **fn** (hold to talk)
   - set System Settings → Keyboard → "Press 🌐 key to" → **Do Nothing**.

   Check: holding fn and speaking types into a note. From now on, they can answer by voice.
3. `bash SEED/seed.sh shell-env`. It writes PATH and the agent defaults into `~/.bash_profile`, `~/.bashrc` and `~/.zprofile`, keeping what's already there. Bash also picks up anything zsh adds to PATH, now and later, such as an install line they paste into `~/.zshrc`.
4. **Your tools.** Run `bash SEED/seed.sh agent-tools`. It installs the CUA driver and Ardia.
   - Run `cua-driver permissions grant`, which brings up macOS's prompts (the installer skips its own guide without a terminal). They grant Accessibility and Screen Recording. Check with `cua-driver doctor` before using it.
   - In Ardia, they import their old browser's profile (signing out of the bank first, if round 1 said so). Leave saved payment cards out of the import if Ardia offers the choice; agents never need them. Then install the **Command Line** plugin from Ardia's settings; you can click through that part with the CUA driver.
5. **Restart T3, so your shell finds the new tools.** T3 started before they existed, so your own PATH doesn't include them yet.
   - Write the record first.
   - Ask them to quit T3 (⌘Q) and open it again, go back to this chat, and say "continue".
   - Check, after the restart: `cua-driver doctor` passes, `command -v ardia` finds it, and Ardia reads `https://example.com` in a background tab and gets "Example Domain" (Ardia's own skill shows how).

From here, do the clicking yourself (see "Do the clicking yourself").

## 3. Foundation, workspace, then move into T3

1. `bash SEED/seed.sh foundation`. It installs Git, Node, Python, Bash and T3 Code with Homebrew (T3 is already there if you are in it). It prints `NEEDS-PERSON` lines that make Bash the login shell; they paste each one.
2. **Restart T3 once more,** as in step 2, so its agents start in the new login shell.
3. If `look` said a provider's command comes from inside an app (for example `codex` inside the Codex app), run `bash SEED/seed.sh provider codex` (or `claude`) now. Then removing the app later doesn't break T3.
4. `bash SEED/seed.sh workspace <folder> "<name>" "<language>"`. It copies the workspace, fills in the placeholders, creates `Files/` and makes the first commit. Then move the record to `<folder>/Handbook/setup-<date>.md` with `Status: in progress` on its first line, and commit.
5. **The `t3` command.** T3 sets it up on first launch. If `command -v t3` finds nothing, open Settings → About → **t3 command** → **Add to PATH**, then open a new chat.
6. **T3's Welcome page.** You're in T3, so they went through it to start this chat. Make sure nothing was skipped:
   - the default provider is set up and signed in (Settings → Providers)
   - any other provider they pay for is added there too (the sign-in is theirs)
   - their existing projects and chats were imported. If not, the Welcome page reopens from Settings → About.

   Tell them: T3 imports Claude Code, Codex and Pi chats from the last 30 days, and chats from other apps stay where they are.
7. **Move into the Home project.** Run `t3 project add <folder> --title Home`, then:

   ```
   t3 thread start <folder> "Continue the computer setup as its orchestrator. Read all of ~/seed-setup/SETUP.md (its rules apply throughout) and the record in Handbook/, then carry on from step 4." --title Setup
   ```

   Before starting it, write "handed over to the Setup chat" in the record. If the record already says so, don't start a second one: find the existing Setup chat with `t3 thread list --project <folder>`. Tell them: "Go to Home, then Setup. I'll carry on there." Once the Setup chat has answered, stop and settle this chat (`t3 thread settle <id>`; `t3 thread list --json` from your working folder shows the id). The Setup chat owns steps 4 to 9. If you are already a chat in the Home project, just continue.

**Check:** T3 shows the Home project and the Setup chat; the provider answers a one-line message there; `git -C <folder> log` shows the first commit.

## 4. The rest of the tools, and the sign-ins

`bash SEED/seed.sh tools` (add `--no-whatsapp` if round 1 said no). Keep a list of every `SKIP`: each skipped tool's sign-in, check, Handbook row and intro item is skipped too, and the Handbook says why. It installs gwscli (Google's own tool for Gmail, Calendar and Drive), wacli, remindctl, imsg, memo, Tailscale and tldraw office, and skips whatever step 2 already installed. Every line should be `PASS` or `SKIP`. Installers print their own output; if one asks for a password, they type it. Everything is installed, even tools they won't use yet: the Handbook points to each one.

Then, in order:

1. **Google, with gwscli.** Follow Google's agent setup guide, https://developers.google.com/static/workspace/guides/workspace-cli-agent-setup.md.txt, with these changes:
   - Skip its install step; `tools` already installed gwscli.
   - If it installs gwscli's agent skills, put them in `<folder>/Agents/skills/` and run `seed.sh link <folder>` again, so every provider gets them.
   - Run `gwscli logging off`.
   - Use Ardia, where they're signed in to Google, to work through the Google Cloud console yourself: create a Personal-mode **Desktop** client, and leave "Use this client for an AI-powered agent" on. Google's consent and "Allow" screens are theirs to click.
   - Do the guide's sign-in steps as written: they check for an existing sign-in first and confirm before replacing one. Register the downloaded client file with `gwscli auth setup`, then run `gwscli auth login --bundle=readonly` in the background and wait while they finish in the browser. Delete the downloaded client file afterwards, as the guide does.
   - Check: `gwscli auth status` shows them signed in, and `gwscli calendar list_events` and `gwscli gmail search_threads` return results. Use `--help` for the flags.
   - Agents start read-only, enforced by Google. When a task needs to change something, the agent asks, then runs `gwscli auth login "<command>"` for just that command.
   - Also connect the default provider's own Google connector, if it has one: Claude's Gmail, Calendar and Drive connectors in claude.ai settings, ChatGPT's Gmail and Drive apps for Codex, or Antigravity's Google plugins.
2. **WhatsApp** (if round 1 said yes).
   - Run `WACLI_READONLY=0 wacli auth`. Pairing writes to its store, and the read-only default refuses it. They scan the QR code it shows: on the phone, WhatsApp → Linked devices → Link a device. Wait for the first sync.
   - Run `bash SEED/seed.sh wacli-sync`, which keeps it current in the background.
   - Check: `wacli --json chats list --limit 1`.
3. **T3 becomes the browser.** Use the CUA driver:
   - System Settings → Desktop & Dock → Default web browser → **T3 Code**. Their confirmation click, if macOS asks, is theirs.
   - Quit the old browser.
   - In T3 Settings → Browser → Browser profiles → **Add profile** → **Import from** that browser. The keychain prompt is theirs to approve.
   - Safari needs Full Disk Access for T3 during the import. That's a permission they grant, and they revoke it afterwards unless round 1 kept it for Messages.
   - Turn on Settings → Browser → **Agent browser access**.
   - Some sites ask for one more sign-in after an import; do those together.
   - Check: open their webmail in T3's Browser panel and see them signed in.
4. **Tailscale.** If `tools` printed a `NEEDS-PERSON` line for Tailscale, they paste it first. They sign in.
   - In Ardia, open the Tailscale admin console's DNS page and turn on MagicDNS.
   - The HTTPS certificates switch is theirs to click, since the plan told them what it publishes.
   - Check: `tailscale status` shows this computer.
5. **tldraw office.** Open it once, and accept if it offers to install its agent skills. If it closes straight away, leave it installed, add a `Board/later/` item to try again after the next macOS update, and move on.
6. **Reminders, Notes, Messages.**
   - Run `remindctl authorize` and `memo notes`; they click Allow on each prompt.
   - If round 1 said yes to Messages, they turn on T3 Code in System Settings → Privacy & Security → Full Disk Access, and T3 restarts. Check, from a T3 chat: `imsg chats --limit 1 --json`.
   - If round 1 said no, `imsg` stays unused; say so in the Handbook.
7. **Privacy.** If round 1 said yes, turn off model training on the provider's privacy or data-controls page in Ardia or T3's Browser.

**Check:** every check above passes. Write the results into the setup record.

## 5. Move in

1. `bash SEED/seed.sh link <folder>`. It links the house rules into every provider's global instructions file, and the skills (`guide`, `catch-me-up`, `show-it`, `interview-me`) into every skills folder.
   - For each `ARCHIVED` line, read the archived file (it's kept, so nothing is lost). Fold anything worth keeping into `<folder>/Agents/AGENTS.md` under "Kept from before", show them, and commit. Codex reads skills from `~/.agents/skills`, so it gets them too.
   - A `FAIL` about an existing skill means one of theirs has the same name. Ask before changing anything.
2. **From a new T3 chat** (T3 starts agents from its own environment, not Terminal's):
   - Run `bash ~/seed-setup/seed.sh check <folder>` (add `--no-whatsapp` if needed).
   - Run `echo $WACLI_READONLY`, which should print `1`.
   - If a tool or the variable is missing there, add it in Settings → Providers → the provider → Environment variables, and check again.
3. **Their projects.** Register each project `look` found, where it is: `t3 project add <path>`. Skip any the import already added. Don't change anything inside them.
4. **T3 settings.** These names are as of T3 0.1.18; if one has moved, search Settings for it. Use a T3 tool where one exists, and the CUA driver for the rest.

| Setting | Value |
|---|---|
| Settings → Threads → New threads → Permissions | **Auto**. Providers without Auto fall back to Supervised |
| Settings → Threads | auto-settle on |
| Settings → General | Working section on |
| Notifications | only when a thread needs them |
| Settings → Voice → Transcribe with | this computer (set in step 1; check it's still so); **Clean up transcripts** off |
| Appearance | their round-1 answer (`t3_theme_set`) |
| System Settings → General → Login Items | add T3 Code |
| Staying awake (they paste) | `sudo pmset -c sleep 0`. On the charger, the computer doesn't sleep. The phone and the intro need it on with the lid open |

5. **The Board.** In the Home project, run the **Board** action from the chat's actions menu. Check: the board opens in T3's Browser panel with four columns: Needs you, Doing, Later and Done.
6. Commit: "Set up rules, skills and T3".

## 6. Phone

**Only if round 1 said yes to the phone.** Otherwise skip this step, and put a `Board/later/` item offering it.

1. On the computer, turn on Settings → Sharing & access → **Require approval for new devices** first, then **T3 Connect**, and sign in.
   - They install **T3 Code** from the App Store or Google Play and sign in to the same account on the phone.
   - They approve the phone on the computer.
2. They install **Tailscale** on the phone and sign in to the same account. On the computer, turn on Settings → Sharing & access → **Tailscale HTTPS**.
3. **Notifications.**
   - On the computer, turn on **Publish agent activity** (the plan told them it sends chat titles through T3's relay).
   - On the phone, they turn on **Device Notifications** in T3's settings and allow them.
   - Set both to fire only when a thread needs them.
4. **Only if round 1 said yes to SSH:**
   - Turn on System Settings → General → Sharing → Remote Login, with "Only these users" set to their user.
   - They install an SSH app on the phone (for example Termius) and connect to the computer's Tailscale name.
   - Tell them any device on their tailnet can now reach the computer.

**Check:** from the phone, they send "hello" to a new chat in Home and see the reply. From the computer, start a chat that asks them a yes-or-no question; the phone shows a notification.

## 7. Clean up the old apps

Run `bash SEED/seed.sh apps`. Then, for each app chosen in round 1:

1. **Say what happens to its chats.**
   - Claude Code, Codex and Pi chats from the last 30 days are in T3.
   - Chats in the Claude, ChatGPT and Gemini apps stay in those online accounts.
   - Chats in Cursor, Windsurf, Antigravity, OpenCode or Copilot stay inside that app. If they want those, export them first.
2. `bash SEED/seed.sh quit-app "<App>"`. It quits the app and takes it out of Login Items.
3. **Only after a yes for that one app:** `bash SEED/seed.sh trash-app "<App>" --confirmed`. It moves the app to the Trash, without emptying it, and leaves its data alone. It refuses if a provider's command still lives inside that app; run `seed.sh provider …` first.

**Check:** `seed.sh apps` shows none of the chosen apps running or at login, and T3's providers are still ready.

## 8. Check and write it down

1. From a T3 chat, run `bash ~/seed-setup/seed.sh check <folder>` (add `--no-whatsapp` if round 1 said no). Every line should be `PASS`, apart from tools round 1 ruled out. Note the result in the setup record.
2. Fill in `<folder>/Handbook/README.md`:
   - For every installed tool: what it's for, how to start using it, how it was installed (its Homebrew formula or cask, or its official installer), how to check it, how to fix it, how to remove it. Write the commands themselves, so the Handbook works without anything from setup.
   - Accounts: where each is signed in, never a password.
   - Where things live: the workspace, projects, Files, the phone, Tailscale, the wacli background sync (`local.wacli-sync`), and the shell startup block.
3. Commit: "Record the setup".

**Check:** the Handbook names every tool with a working check, and `git status` is clean.

## 9. Hand over

1. **The Intro chat.** Run:

   ```
   t3 thread start <folder> "Use the guide skill, intro set-up step. The daily time is <time from round 1>." --title Intro
   ```

   That chat creates its own schedule, bound to itself, and commits the schedule's id in `Handbook/intro.md`. Check: Settings → Scheduled tasks shows "Intro" with its next run, posting to the Intro chat.
2. **The Welcome chat.** Run `t3 thread start <folder> "Use the guide skill, welcome step." --title Welcome`.
3. **Leave nothing of Seed.**
   - If T3 registered `~/seed-setup` as a project, remove it: `t3 project remove ~/seed-setup`. `finish` checks this.
   - Set the record's first line to `Status: done`, and commit.
   - Run `bash ~/seed-setup/seed.sh finish <folder>`. It checks three things: nothing in the workspace points back to setup (apart from the record), no T3 project points at `~/seed-setup`, and the workspace is committed. Then it deletes `~/seed-setup`.
4. **The last message in this chat:**
   - what's set up, in five lines or fewer
   - where things are: the Home project, the Board action, `Help.html`
   - one next step: "Open the Welcome chat."

   Then settle this chat: `t3 thread settle <id>`. Find the id with `t3 thread list --project <folder> --json`; it's the chat titled "Setup".

**Check:** the Welcome and Intro chats exist; the Intro schedule shows its next run; `~/seed-setup` is gone; the workspace's `git status` is clean.
