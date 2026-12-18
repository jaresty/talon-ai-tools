---
name: bar
description: bar CLI — structured prompting tool. Use whenever the user names bar tokens (e.g. "bar build probe mirror", "run bar show full"), wants to run bar build, apply bar tokens, build a workflow, or get help with bar commands. Covers autopilot, workflow, suggest, manual, dictionary, and all bar token usage.
allowed-tools: Bash(bar:*)
---

# bar

bar is a structured prompting CLI that shapes LLM responses via token axes (task, completeness, scope, method, form, persona).

## Start here

If the tokens are already known (e.g. "run bar build probe mirror"), run `bar build` directly —
it embeds every active token's definition, so no skill or reference load is needed.
Pass tokens joined with `+` (e.g. `bar build probe lag+lever`) through exactly as written:
`+` binds scope or method tokens into one token, and the order of the parts matters.

Otherwise, if you have not yet run `bar skills list` this session, run it before any
`bar skills get` command — its output tells you which skill to load and when:

```bash
bar skills list
```

Then load the matching skill before responding:

```bash
bar skills get <name>
```

## Skill dispatch

If the user invokes `/bar suggest`, `/bar workflow`, `/bar autopilot`, etc., treat the
suffix as a skill name — run `bar skills get bar-<suffix>` rather than looking for a
matching CLI subcommand. These are skills, not native subcommands.

```bash
# /bar suggest  →
bar skills get bar-suggest

# /bar workflow  →
bar skills get bar-workflow
```

Do not reject a `/bar X` invocation because `bar X` fails as a shell command — check
the skill layer first.

Exception: `/bar step <token>` (or a `+`-joined token) is a native subcommand. Run `bar step <token>` and apply
the lens it prints to your next response only — no subject, no task, no build.

## Quick reference

```bash
bar build <tokens> --subject "..."            # build a structured prompt
bar build probe fail+time --subject "..."     # "+" joins scope/method tokens into one
bar build <tokens> --subject "..." \
  --addendum "extra context or constraints"   # append additional context
bar help llm                                  # full token reference for LLM agents
bar skills list                               # list available skills
bar skills get <name>                         # load a specific skill
bar install-skills [--location PATH]          # install this stub to ~/.claude/skills
```
