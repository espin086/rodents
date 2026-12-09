# README standard: value first

Every project README answers a visitor's questions in the order they ask them. A hiring manager,
a product lead or a possible user decides in the first screen whether the project is worth their
time, and their first question is what it does for them, not how to install it. So the README
leads with value and keeps setup and internals lower down, where a developer who has already
decided goes looking for them.

| Order | Question the visitor asks | Section |
|---|---|---|
| 1 | What is this, in one line? | Banner and value sentence |
| 2 | Is it real and kept up? | Status badges |
| 3 | Why would I care? | `## Why it matters` |
| 4 | What can I do with it? | `## What you can do with it` |
| 5 | Show me. | `## See it in action` |
| 6 | How do I try it? | `## Get started` |
| 7 | How is it built? | `## How it works` (with **Built with** logos) |
| 8 | Where is it going? | `## Status and roadmap` |
| 9 | I want to work on it. | `## For developers` |

## Rules

1. **The first screen has no commands.** Banner, value sentence and status badges only. The first
   shell block is in "Get started".
2. **The value sentence names who and what outcome.** "Estimates what a listed home costs to repair
   and what it returns as a rental, a flip or a BRRRR deal" beats "A Python toolkit for real estate
   data". It is one bold sentence, under 35 words, with no tool names.
3. **"Why it matters" is the problem, not the product.** Two to four sentences: who has the problem,
   what it costs them today (time, money, risk, with a number where there is one), and what changes
   with this project.
4. **"What you can do with it" is a table of outcomes.** Four to seven rows. The left column is what
   the reader wants to do, in their words; the right column is what the project gives them. No
   function names in this table.
5. **Every claim is something the code does today.** Planned work goes under "Status and roadmap",
   marked as planned. A screenshot or sample output in "See it in action" comes from a real run.
6. **Status badges are live.** CI, coverage, CodeQL and license badges read from the repository.
   A static badge that claims a result ("passing", "secure", "100%") is not allowed.
7. **Technical detail moves down, it is not deleted.** Install paths, layout, workflow and docs
   links go in "How it works" and "For developers", or in a linked file under `docs/`.
8. **Plain words.** No hype ("powerful", "seamless", "cutting-edge"), no em dashes, no emoji in
   headings. Numbers beat adjectives.

## Look

One palette across every project, the profile page and the terminal UI, so the work reads as one
body of work.

| Role | Hex | Used for |
|---|---|---|
| Ink | `#0f172a` | banner background, badge label color |
| Sky | `#38bdf8` | accent gradient start, category badge |
| Emerald | `#34d399` | accent gradient end, "in use" status badge |
| Indigo | `#8B9BFF` | "in development" status badge, interface badge (matches the TUI primary) |
| Amber | `#F5B544` | "experimental" status badge |
| Slate | `#cbd5e1` | banner tagline |
| White | `#f8fafc` | banner title |

**Banner.** `docs/assets/banner.svg`, 1280 by 280, the project's name in monospace and the value
sentence, shortened, as the tagline. Copy this file's banner and change the two texts and the
`<title>` and `<desc>`. The banner carries its own dark background, so it reads the same in GitHub's
light and dark themes.

**Badges.** Status badges sit on one line under the value sentence. Tool logos use each tool's brand
color with its logo, in the **Built with** row under "How it works". On the profile page each project
also gets a category, a status and an interface badge in the house colors:

```markdown
![type](https://img.shields.io/badge/type-AI_data_pipeline-38bdf8?labelColor=0f172a)
![status](https://img.shields.io/badge/status-in_use-34d399?labelColor=0f172a)
![runs as](https://img.shields.io/badge/runs_as-CLI_%C2%B7_API_%C2%B7_MCP-8B9BFF?labelColor=0f172a)
```

## Skeleton

Copy this into a new README and fill each part. Delete a section only when it truly does not apply
(a library with no UI has nothing to screenshot; show sample output instead).

````markdown
<p align="center">
  <img src="docs/assets/banner.svg" alt="<name>: <tagline>" width="100%">
</p>

**<Value sentence: who it is for and the outcome they get.>**

[![CI](<ci-badge>)](<ci-url>)
[![License](<license-badge>)](<license-url>)

## Why it matters

<Who has the problem. What it costs them today. What changes with this project.>

## What you can do with it

| You want to | <name> gives you |
|---|---|
| <reader's goal> | <outcome> |

## See it in action

<Screenshot, GIF or real sample output, with one line saying what it shows.>

## Get started

```bash
<three to five commands from a clean machine to the first useful result>
```

## How it works

<Two or three sentences, or a small Mermaid diagram.>

**Built with**
<logo badges>

## Status and roadmap

<In use, in development or experimental. What is next, linked to issues.>

## For developers

<Install paths, layout, workflow, links to CONTRIBUTING, docs and runbooks.>

## License

<License name and link.>
````
