---
name: show-it
description: Show results as a page in the T3 chat instead of describing them, using html_preview then html_render. Use for any plan, options, comparison, schedule, summary, chart, checklist or before-and-after, and whenever the person needs to see something.
---

# Show it

When the person needs to see something, show a page. Don't describe it.

## How

1. Write one self-contained HTML file: inline `<style>`, no external files. Save
   it in the project it belongs to, or in the workspace's `Archive/pages/` if it
   is a one-off.
2. Check it with T3's `html_preview`. Fix anything cut off, overlapping or
   unreadable.
3. Show it with `html_render`, passing the height `html_preview` reported.
4. Write only what the page doesn't say: the decision you need, or the next step.

If your provider can't call T3's tools, save the file and give its full path. T3
opens it in its file viewer or Browser panel.

## Make it good

- **Theme.** Use T3's theme variables (`--background`, `--foreground`, `--muted`,
  `--card`, `--border`, `--primary`, `--radius`, `--font-sans`), so the page works
  in light and dark. Leave `html` and `body` without a background or an outer box.
- **Width.** It must read on a phone, about 360 px wide. Use fluid widths, and wrap
  wide tables in a scrolling box.
- **Words.** Plain words, short labels, real numbers, units included.
- **One message.** Put the most important thing first. If there's a choice, show
  the options side by side, with your recommendation marked.
- **Honesty.** Say what you checked and what you didn't, on the page.
- **Before and after.** For a change to their files (a tidy-up, a reorganisation),
  show what moves where, how many items, and what goes to `Archive/`.

## Not for

Long text they'll keep editing belongs in a document file, not a page. A single
fact doesn't need a page either; just say it.
