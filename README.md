# Seed

Seed sets up your computer so that [T3 Code](https://t3.codes) is how you use it. T3 is one app for all your AI agents, whichever AI plan you already pay for: Claude, ChatGPT, Gemini or others. Seed connects your email, calendar, files, WhatsApp, browser and phone, and gives you a workspace your agents keep tidy.

You don't install Seed yourself. Your AI agent does it, once, and then Seed deletes itself. Everything it leaves behind is yours.

## Start

Open the AI agent you already use, whether that's Claude Code, Codex or any other agent that can run commands on your computer. Tell it:

> Set me up from https://github.com/beejsbj/seed

If that agent isn't T3, it installs T3 Code, opens it and copies that same sentence for you. You sign in to your AI plan there, start a new chat, and paste. The rest happens inside T3.

**No agent yet, on a Mac?** Open the Terminal app, paste this line, and press Return:

```
curl -fsSL https://raw.githubusercontent.com/beejsbj/seed/main/start.sh | bash
```

It installs Homebrew and T3 Code if they're missing, downloads Seed, opens T3 and copies your first message, so you can just paste it. It signs in to nothing and changes nothing else. Then follow the steps it prints. They're the same as steps 2 and 3 below.

**Or, with no Terminal at all.** It's about ten minutes of clicking:

1. Download T3 Code from [t3.codes/download](https://t3.codes/download), open it, and choose **Skip for now** when it offers T3 Connect.
2. On the Welcome page, choose **Set up** next to the AI you pay for. Claude Code installs itself from there. For ChatGPT (Codex), Gemini (Antigravity) and others, choose **Add more agents**. Sign in when it asks.
3. Choose **Start**, start a new chat with no project, and type the sentence above.

Set aside about 90 minutes and keep your phone nearby. You can talk instead of type the whole way through: in T3, use the microphone in the message box. You'll be asked to sign in to a few things, and your agent does the rest.

## What happens

1. **Your agent looks at your computer and shows you a plan.** Nothing changes until you say yes.
2. **It installs everything at once:**
   - T3 Code
   - Git, Node, Python, and a current Bash as your terminal's shell
   - [gwscli](https://developers.google.com/workspace/guides/workspace-cli), Google's own tool, for Gmail, Calendar and Drive in every provider, plus your provider's own Google connector if it has one
   - [wacli](https://github.com/openclaw/wacli) for WhatsApp
   - on a Mac, [remindctl](https://github.com/openclaw/remindctl), [memo](https://github.com/antoniorodr/memo) and [imsg](https://github.com/openclaw/imsg) for Reminders, Notes and Messages
   - the [Ardia](https://ardia.dev) browser, as a second browser agents can drive
   - the [CUA driver](https://cua.ai/docs/cua-driver), so agents can use your desktop apps
   - [tldraw office](https://office.tldraw.com), a whiteboard you and your agents can both draw on
   - [Tailscale](https://tailscale.com), a private link to your phone
   - [FluidVoice](https://www.fluidvoice.com) for dictation: hold **fn** and speak, in any app
3. **It moves you in:**
   - T3 becomes your web browser, with your existing sign-ins imported, so you and your agents browse in the same place
   - your recent Claude Code, Codex and Pi chats go into T3 (chats in other apps stay where they are)
   - your projects are registered where they already are
   - it creates your workspace and sets T3 up
4. **It sets up your phone:** the T3 app and Tailscale, so you can talk to your agents from anywhere.
5. **It quits the separate AI apps you won't need any more.** It removes one only if you say yes, and only after that app's chats are in T3.
6. **It checks everything, writes down what it did, and opens a Welcome chat in T3.**

After that, a short daily intro shows you one thing at a time. It starts with ordinary chores: tidying your Downloads, Desktop, Documents and Drive. When the intro is finished, it removes itself.

## What you end up with

```
~/Workspace/          your workspace (you choose the name), the "Home" project in T3
  AGENTS.md           about you, for your agents
  Agents/             house rules and skills every agent reads, whichever provider
  Board/              what your agents are working on, and what needs you
  Handbook/           how this computer is set up, and how to fix it
  Projects/           new projects (your existing ones stay where they are)
  Files/              papers you keep (never uploaded to git)
  Archive/            agents move things here instead of deleting them
  Help.html           what to do if T3 itself won't open
```

Press **Board** in T3 to see the board.

## Good to know

- **Your agent is your support.** Nobody maintains your setup for you, and that's on purpose. Ask your agent "how do I…?" or "this is broken". It reads `Handbook/`, which records how every piece was installed and how to fix it. If T3 itself won't open, open `Help.html` in any browser.
- **Privacy.** Anything an agent reads, such as an email or a document, is sent to the AI provider you use. Setup walks you through that provider's setting for not training on your data.
- **Signed in as you.** T3's browser gets your existing sign-ins, so agents can use those websites as you. They still ask before paying, submitting or sending.
- **WhatsApp.** wacli isn't an official WhatsApp app, so linking it carries a small risk to the account. Setup asks first.
- **Cost.** Seed and T3 Code are free. Your agents run on the plan you already have, and T3's Usage page shows how much you've used.
- **Asking first.** Agents ask before they send, post, share, pay, accept or delete anything. Google and WhatsApp access start read-only, and sending needs your yes. Some actions can't be undone: a sent message, a submitted form, a removed app.
- **Setup runs once.** If it stops partway, open a chat and say "continue the computer setup". Your agent picks up where it stopped.

## Mac first

Seed is tested on macOS. Elsewhere:

- **Windows**: untested.
  - Linking one rules file into every agent needs Developer Mode, so setup copies the files instead and leaves a `sync` step.
  - FluidVoice for Windows is in beta.
  - Check the CUA driver and Ardia's Command Line plugin on the day.
  - T3 can import browser sign-ins only from Firefox, Zen and Helium.
  - T3's "keep running in tray" is in Labs.
- **Linux**: untested, and FluidVoice for Linux is in beta.

If you're not on a Mac, your agent will tell you this before starting and ask whether to go on.

## For agents

Read [SETUP.md](SETUP.md) and follow it from the top. [seed.sh](seed.sh) does the mechanical parts (installs, links, checks) so any model can run setup; the files it copies onto your computer are in [home/](home/).

## License

MIT, see [LICENSE](LICENSE). The `interview-me` skill is adapted from Matt Pocock's skills, under MIT. See [THIRD_PARTY.md](THIRD_PARTY.md).
