---
name: publish-acorn
description: Publish a single-page HTML app (usually a Claude artifact built in this session or an earlier one) to the user's Acorn Gallery on Cloudflare Workers (<name>.<subdomain>.workers.dev), so it gets a plain web URL they control and can be installed as an app, and ship later changes to an acorn that is already published. Use when the user says "publish this as an acorn", "ship it to the gallery", "ship it to acornjar", "make it an acorn", "add it to acorns", "publish this as an applet", or says "ship it" / "deploy it" about a page that is already an acorn. When they say "ship it", "deploy it", "webify this" or "give this a real URL" about a page that is not an acorn yet, ask first whether it goes to the gallery, because not every artifact does. Not for full projects with a backend or build step (those get their own repo), and not for the claude.ai artifact itself.
---

# Publish an acorn

The steps live in `docs/publishing.md` in the gallery repo, so every coding
agent follows the same recipe. This skill is the Claude Code entry point:
read that file and follow it, together with the repo's `AGENTS.md` rules.

**Find the repo.** It is the one this skill lives in, at
`.claude/skills/publish-acorn/`. If this file was reached through a symlink
(for example from `~/.claude/skills/`), run `realpath` on it and go up three
folders. Read the repo's `README.md`, `AGENTS.md` and `docs/publishing.md`
before the first publish in a session.

**Claude Code specifics** that the shared guide mentions:

- If the page only exists as a claude.ai artifact, read its URL with the
  Artifact tool (`action: "read"`) and use the file it saves (step 1).
- To look at the build (step 6), open `dist/<name>/` in the browser pane at
  laptop and phone width.
- When changing an existing acorn, publish the working file back to the
  acorn's claude.ai artifact so the user can preview each round, and ship
  only when they say so.
