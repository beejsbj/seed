# Handbook

How this computer is set up, written by agents for agents and for {Name}. When
something needs to be found, used or fixed, start here. One page owns each topic;
other pages point to it. Every checked fact carries the date it was checked.
Anything {Name} hasn't decided is marked `undecided`. Passwords and keys are never
written here, only where they live.

| Page | What it holds |
|---|---|
| this page | where things live, and every tool: what it's for, how to check it, how to fix it |
| `intro.md` | the daily intro list, until it's finished |
| `setup-YYYY-MM-DD.md` | what setup did and checked, step by step |
| new pages | a how-to, written the second time a task comes up |

## Where things live

| What | Where | Checked |
|---|---|---|
| Workspace (the Home project in T3) | `{Workspace}` | |
| House rules for every agent | `{Workspace}/Agents/AGENTS.md`, linked from each provider's global file | |
| Skills | `{Workspace}/Agents/skills/`, linked into `~/.claude/skills`, `~/.agents/skills`, `~/.gemini/config/skills` | |
| Their existing projects | registered in T3 where they are: <!-- list --> | |
| Papers | `{Workspace}/Files/` (not in Git; part of the computer's normal backup) | |
| Removed things | `{Workspace}/Archive/` (not in Git; nothing is deleted) | |
| Phone | T3 app through T3 Connect; Tailscale | |
| Accounts | <!-- service: which account, signed in where (never the password) --> | |

## Tools

One row per tool. Setup fills this in, and agents keep it current. Delete the rows for tools this computer doesn't have, such as the Mac-only ones elsewhere.

| Tool | For | Start with | Installed by | Check | Fix | Remove |
|---|---|---|---|---|---|---|
| T3 Code | the one app: chats, projects, Browser, voice, phone | open T3 | | `t3 --version` | | |
| <!-- provider --> | | | | | | |
| <!-- provider's Google connector, if connected --> | Gmail, Calendar, Drive inside that provider | | | | | |
| gwscli | Gmail, Calendar, Drive, Docs, Sheets (Google's own; signed in read-only) | "what's on my calendar today?" | | lists today's events | signed out: `gwscli auth login --bundle=readonly` | |
| wacli | WhatsApp search, read, send (read-only by default; unofficial client) | "find the message from … about …" | LaunchAgent `local.wacli-sync` keeps it current | `wacli --json chats list --limit 1` | re-link: WhatsApp → Linked devices; `launchctl kickstart -k gui/$(id -u)/local.wacli-sync` | |
| T3 Browser | the default web browser; agents browse signed in as {Name} | open any link | | an agent opens a signed-in site | re-import: Settings → Browser → Browser profiles | |
| Ardia | a second browser agents can drive | "use Ardia for …" | | `ardia --version` | | |
| CUA driver | agents use desktop apps | "change this setting for me" | | lists open windows | re-grant Accessibility, Screen Recording | |
| tldraw office | a whiteboard both can draw on | "sketch this on the whiteboard" | | opens | | |
| remindctl (Mac) | Apple Reminders | "remind me to … on Friday" | | `remindctl status` | re-grant Reminders access | |
| memo (Mac) | Apple Notes | "find my note about …" | | `memo notes` | re-grant Automation for Notes | |
| imsg (Mac) | Messages (asks before sending) | "what did … text me about …?" | | `imsg chats --limit 1 --json` | needs Full Disk Access for T3 | |
| Tailscale | the private link between devices | | | `tailscale status` | | |
| FluidVoice | dictation everywhere: hold **fn** | hold fn and speak | | types into a note | re-grant Microphone, Accessibility | |
| Bash (login shell) | agents' and Terminal's shell; picks up anything added to zsh's PATH | | `~/.bash_profile`, `~/.bashrc`, `~/.zprofile` (the "computer setup" block) | `echo $SHELL` | delete `~/.cache/zsh-path` to re-read zsh | |
| Git, Node, Python | undo history; runtimes | | | `git --version`, `node --version`, `python3 --version` | | |
| Board | what agents track and what needs {Name} | **Board** in the Home project | `Board/board.py` | the page opens | `python3 Board/board.py` in a terminal | |
