# Board

Where agents keep track of work that outlasts a chat, and of anything waiting on
the person. Any agent can use it with ordinary file tools. **Board** in T3 (the
Home project's actions) opens it as columns in the Browser panel.

## Lanes are folders

| Folder | Meaning |
|---|---|
| `needs-you/` | The person is the next one to act: a decision, a yes, a sign-in, a physical task. |
| `doing/` | An agent is working on it, or will on its next run. |
| `later/` | Worth doing, not now. Maps (below) live here. |
| `done/` | Finished, with a line saying how it was checked. |

Changing lane means moving the file. Git records the move.

## One file per task

Name it `YYYY-MM-DD-short-slug.md`, the date it was created. Never add a counter.

```markdown
---
title: Renew the passport
ask: Renew online or at the office?
recommend: Online. It takes 15 minutes and costs the same.
answer:
threads: [0a1b2c3d-...]
parent:
blocked-by: []
---
- 2027-01-04 · found the form and the fee; needs their choice.
```

- `title` is required.
- `ask` and `recommend` are required in `needs-you/`. The question has to be one
  the person can answer from this file alone.
- `answer` is filled in when they answer, from the board or in a chat.
- `threads` lists the T3 chat ids that worked on it. An answer from the board is
  sent to the first one.
- `parent` and `blocked-by` are for maps (below). Leave them empty otherwise.
- Below the header is the log. Only ever add lines to it: `- YYYY-MM-DD · what
  happened`. Never rewrite earlier lines.

## Rules

- Before creating a task, look for an existing one and add to it.
- Nothing moves to `done/` without a log line saying how it was checked.
- Show at most three `needs-you/` items at once, the most important first.
- A `needs-you/` item untouched for 14 days is asked again, in a better way, or
  moved to `later/` with a log line saying why.

## Maps

For an effort that spans several sittings (the `interview-me` skill), the map is a
task in `later/` with `title: Map: <destination>`. Its body has the sections
Destination, Notes, Decisions so far, Not yet specified and Out of scope. Each
open question is its own task with `parent:` set to the map's file name and
`blocked-by:` listing the file names of tasks that must be settled first.
