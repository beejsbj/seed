---
name: interview-me
description: Interview the person in rounds until a plan, decision or idea is fully thought through, and keep a map on the Board when it spans several sittings. Use when they want to think something through, stress-test a plan, make a big decision, or say "interview me" or "grill me".
---

# Interview me

## Rounds

Map the decision as a tree: every decision branches into the ones that hang off
it. The **frontier** is every decision whose prerequisites are settled, meaning the
questions you can ask now without guessing at answers you haven't heard.

Ask the whole frontier in one round. Number each question, give your recommended
answer, and word it so that "yes" accepts your recommendation:

```
❓ Q1 · <short title>: <the question, with the options if there are any>

➡️ <your recommendation>

---

❓ Q2 · ...
```

Wait for their answers. Each answer moves the frontier: recompute it and ask the
next round. A question that depends on another one still open in this round belongs
to a later round.

**Finding facts is your job, never theirs.** When a question needs a fact (a
price, a date, what's in a file, what an email said), look it up. Send a subagent
for a long search, and ask the rest of the round meanwhile. The **decisions** are
theirs: put each one to them and wait.

You're done when the frontier is empty: every branch visited, nothing silently
assumed. Then show the decisions as one page (`show-it`), and don't act on them
until they confirm.

## When it spans several sittings: a map on the Board

If the effort won't fit one sitting (moving house, choosing a school, starting a
business), save a map so any later session can pick it up. The format is in
`Board/README.md`, under "Maps".

- **The map** is a task in `Board/later/` titled `Map: <destination>`. It has the
  sections Destination, Notes, Decisions so far, Not yet specified and Out of
  scope. It's an index: one line per decision, each pointing at the task that holds
  the detail.
- **Each open question** is its own task with `parent:` set to the map's file name,
  and `blocked-by:` listing the questions that must be settled first. A question
  they must answer goes in `needs-you/`, with your recommendation.
- **Write down only what you can state precisely now.** Anything fuzzier goes under
  Not yet specified. Work beyond the destination goes under Out of scope.
- **Each sitting:**
  1. Read the map.
  2. Take the first open, unblocked question.
  3. Settle it in rounds.
  4. Record the answer on its task and move it to `done/`.
  5. Add a line to Decisions so far.
  6. Write down any new questions the answer makes clear.
- **This is planning, not doing.** The map is finished when nothing is left to
  decide. Doing the work is a separate task they start on purpose.

<!-- Adapted from Matt Pocock's grilling and wayfinder skills (mattpocock/skills), MIT. See THIRD_PARTY.md in the Seed repository. -->
