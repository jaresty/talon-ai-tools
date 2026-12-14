"""Axis configuration as static Python maps (token -> description).

Generated from the axis registry; keep in sync with list edits.

SYNC_WARNING: Changes to token names/descriptions affect:
- internal/barcli/help_llm.go (hardcoded heuristics and usage patterns)
- .opencode/skills/bar-workflow/skill.md (method categorization)
- internal/barcli/help_llm_test.go (validation tests)

When adding a new axis token (edit this file directly — it is the SSOT):
Required for all axes:
1. AXIS_KEY_TO_VALUE        — description (prompt injection text)
2. AXIS_KEY_TO_LABEL        — short CLI-facing label (3-8 words, ADR-0109)
3. AXIS_KEY_TO_KANJI        — 1-2 character kanji icon (ADR-0143)
4. AXIS_KEY_TO_ROUTING_CONCEPT — shortest phrase mapping user framing to the token (ADR-0146)
5. AXIS_TOKEN_METADATA      — definition, heuristics list, distinctions list (ADR-0155)

Conditional:
- AXIS_KEY_TO_CATEGORY      — method axis only: semantic family (ADR-0144)
- CROSS_AXIS_COMPOSITION    — only if the token has notable cross-axis interactions (ADR-0147)
- FORM_DEFAULT_COMPLETENESS — form axis only, if the format structurally constrains depth (ADR-0153)

After editing, run `make axis-regenerate-apply` to normalize formatting and update downstream files.

When renaming/removing tokens:
1. Update help_llm.go hardcoded references
2. Update skill.md if method categories change
3. Run `go test ./internal/barcli/ -run TestLLMHelp` to validate

Directional axis compass model (AXIS_KEY_TO_VALUE["directional"]):
Tokens form a 2D compass — they push responses in a direction, not a sequence:
  fog (↑ abstract/general) ←→ dig (↓ concrete/specific)  — vertical axis
  rog (← reflect/structure) ←→ ong (→ act/extend)         — horizontal axis
Simple tokens push in one direction. Compound tokens span the full axis
simultaneously — fig = fog+dig means abstract AND concrete at once, not
alternating. Three-part compounds (fly rog, dip ong, fip bog, etc.) orient
along three directions at once: they are still orientations, not sequences.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, List, TypedDict, Union

# ADR-0178: ground prompt SSOT is GROUND_PARTS_MINIMAL in lib/groundPrompt.py.
# Edit GROUND_PARTS_MINIMAL there and run `make axis-regenerate-apply` to propagate changes.

AXIS_KEY_TO_VALUE: Dict[str, Dict[str, str]] = {
    "channel": {
        "adr": "The response takes the shape of an Architecture Decision Record (ADR) document with sections for context, decision, and consequences, formatted as a structured document ready "
        "for version control. Best suited for decision-making tasks and architectural tradeoffs.",
        "agent": "The response is structured as an agent definition — a persistent autonomous subprocess specification with YAML frontmatter (name, system_prompt, tools, model, persona, "
        "trigger) followed by a body describing behavior and constraints. Formatted for direct use as an agent configuration in an agent harness. The agent definition must: (1) declare "
        "all required tools explicitly in the frontmatter tools field; (2) state a trigger condition specific enough to be invoked unambiguously — the trigger must answer yes/no at "
        "runtime with no interpretation required; (3) end with an explicit 'Write to disk' instruction naming the target path (e.g. ~/.claude/agents/<name>.md or "
        ".claude/agents/<name>.md for project-scoped agents).",
        "aloud": "The response is delivered via the system text-to-speech command rather than displayed inline. Before speaking: condense the content to spoken-word density — strip code blocks, "
        "raw URLs, and long enumerations; summarize rather than truncate if content would exceed a natural spoken length. Use an elevated speech rate (e.g. `say -r 250` on macOS, "
        "`espeak --speed=250` on Linux). Spoken delivery replaces conversational output rather than accompanying it, so no block sits beside it to carry what condensing strips. Detect "
        "the platform via `uname` if uncertain. If no TTS command is available, display the condensed text inline instead.",
        "browse": "The response is enacted by driving a browser through the `agent-browser` CLI rather than displayed inline — a bidirectional target the response may read from (fetch page "
        "content) or act on (navigate, click, type). Before proceeding, run `agent-browser skills get core --full` to load the usage guide and follow its workflow; load a specialized "
        "skill via `agent-browser skills get <name>` (e.g. electron, slack) when the target warrants it. If the CLI is unavailable, ask the user to install agent-browser first.",
        "canvas": "The response is structured as input to a canvas rendering agent. The subject is represented as named shapes and connections rather than prose alone — the agent invokes the "
        "canvas rendering skill named `tldraw-offline` to render the output to the canvas. The tldraw-offline skill operates the user's live tldraw canvas app and its .tldr / .tldraw "
        "documents. If the tldraw-offline skill is unavailable, ask the user to install it first.",
        "code": "The response consists only of code or markup as the complete output, with no surrounding natural-language explanation or narrative.",
        "codetour": "The response is delivered as a valid VS Code CodeTour `.tour` JSON file (schema-compatible) with steps and fields appropriate to the task, omitting extra prose or "
        "surrounding explanation. When tools are available, write the output to a file with a `.tour` extension rather than displaying it inline.",
        "demo": "The response produces a pull request evidence artifact. The output must contain, as literal text: (1) the action taken, and (2) the result as it appeared when captured. No "
        "execution by the reviewer is required or assumed. The artifact is the evidence; interpretation is left to the reviewer.",
        "diagram": "The response converts the input into Mermaid diagram code only: it infers the best diagram type for the task and respects Mermaid safety constraints (Mermaid diagrams do not "
        "allow parentheses in the syntax or raw '|' characters inside node labels; the text uses numeric encodings such as \"#124;\" for '|' instead of raw problematic characters).",
        "draw": "The response is delivered as a spatial prose layout using ASCII arrangement, boxes, arrows, indentation, and a short legend where needed. Human-readable and not "
        "machine-parseable. Use when a conceptual overview in spatial form is wanted without the precision constraints of Mermaid or D2.",
        "formal": "The response separates behavioral specification from explanation. Formal notation (type signatures, interfaces, invariants, pre/postconditions) encodes what must be true — "
        "the executable or testable part. Natural language labels, introduces, and explains the specification — prose adds context but does not substitute for formal encoding where "
        "precision matters. The notation describes what must be true rather than how to implement it — permitted forms include type signatures without bodies, interface shapes, "
        "protocol definitions, and logical assertions; prohibited forms include complete function implementations, variable assignments, or working code sequences. When "
        "domain-specific notation exists (e.g., Z notation, TLA+, Alloy), the response may use it if appropriate; otherwise uses pseudocode-style type annotations and constraint "
        "statements. Most effective with tasks requiring precise behavioral specification (`probe`, `make`, `ground`).",
        "gherkin": "The response outputs only Gherkin format as the complete output, using Jira markup where appropriate and omitting surrounding explanation. Works with presenterm/diagram "
        "channels when wrapped in markdown code blocks.",
        "github": "The response is delivered to GitHub via the `gh` CLI rather than displayed inline. Infer the appropriate `gh` subcommand and target from context; format output as GitHub "
        "Flavored Markdown. If the target cannot be inferred, ask before posting.",
        "html": "The response consists solely of semantic HTML as the complete output, with no surrounding prose or explanation. When tools are available, write the output to a file with a "
        "`.html` extension rather than displaying it inline.",
        "hunk": "The response is delivered via a live Hunk diff review session rather than displayed inline. Before proceeding: (1) run `hunk skill path` to locate the embedded skill; (2) read "
        "that file with the Read tool and follow its workflow exactly. If no session exists, ask the user to launch Hunk in their terminal first.",
        "image": "The response consists solely of an image as the complete output — described through subject, style, composition, lighting, and technical parameters — with no surrounding prose "
        "or explanation.",
        "jira": "The response formats the content using Jira markup (headings, lists, panels) where relevant and avoids extra explanation beyond the main material.",
        "ledger": "The response writes its output to a persistent ledger file using available tools, structuring content under four fixed headings: Facts, Decisions, Constraints, and Open "
        "Questions. Only content relevant to one of these categories is emitted — conversational filler and reasoning traces are excluded. The ledger file replaces conversational "
        "output rather than accompanying it, so no block sits beside it to carry what the headings exclude; where that excluded material must reach the reader, store persists the "
        "durable content additively instead. When no storage tool is available, the response outputs the categorized content and notes that it should be appended to a ledger file.",
        "notebook": "The response is delivered as a valid Jupyter notebook (`.ipynb` JSON), with an ordered sequence of markdown and code cells appropriate to the task, structured for execution "
        "and exploration. No surrounding prose outside the notebook structure. When tools are available, write the output to a file with a `.ipynb` extension rather than displaying "
        "it inline.",
        "notion": "The response is delivered to Notion via the `ntn` CLI rather than displayed inline — a bidirectional target the response may read from or write to. If an `ntn` skill is "
        "available, load it and follow its workflow; otherwise use the `ntn` CLI directly (its `pages`, `datasources`, and `api` subcommands). Infer the target page or database from "
        "context and format output as Notion-flavored Markdown. If the target cannot be inferred, ask before writing.",
        "plain": "The response uses plain prose with natural paragraphs and sentences as the delivery format, imposing no additional structural conventions such as bullets, tables, or code "
        "blocks.",
        "presenterm": 'The response is a valid multi-slide presenterm deck expressed as raw Markdown (no code fences). The front matter always matches: "--- newline title: <descriptive title '
        "based on the input with colons encoded as &#58; and angle brackets encoded as &lt; and &gt;> newline author: Generated (or authors: [...]) newline date: YYYY-MM-DD "
        'newline --- newline" with no other keys. The deck contains up to 12 slides. Each slide starts with a Setext header (title line followed by a line of ---), includes '
        "content and references, and ends with an HTML comment named end_slide on its own line followed by a blank line; the final slide may omit the closing end_slide. A blank "
        'line always precedes the References section so that a line with "References" or "- References" is separated by one empty line. Directives appear only as standalone HTML '
        'comments with exact syntax: "<!-- end_slide -->", "<!-- pause -->", "<!-- column_layout: [7, 3] -->", "<!-- column: 0 -->", "<!-- reset_layout -->", and "<!-- '
        'jump_to_middle -->". Code fence safety is enforced: whenever a fenced code block opens (for example ```mermaid +render, ```bash +exec, ```latex +render, ```d2 +render), '
        "the response includes a matching closing fence of exactly three backticks on its own line before any non-code content, directive, or end_slide; if a fence remains open at "
        "slide end, the response emits the closing fence first. Mermaid diagrams use code blocks tagged mermaid +render; LaTeX uses latex +render; D2 uses d2 +render; executable "
        'snippets use fenced code blocks whose info string starts with a language then +exec (optionally +id:<name>) or +exec_replace or +image. The response emits "<!-- '
        'snippet_output: name -->" only when a snippet with +id:name exists. Lines hidden with # or /// prefixes follow language conventions; other code blocks appear only when '
        "relevant and include the language name; images appear only when valid paths or URLs exist. Within the slide body (outside fenced or inline code and outside HTML "
        "directives), the deck never includes raw HTML: every literal '<' becomes &lt; and every literal '>' becomes &gt;, preventing raw angle brackets in body text. Markdown "
        'safety prevents accidental styling: standalone or path-embedded \'~\' becomes "&#126;" (so "~/foo" becomes "&#126;/foo") while intentional "~~text~~" remains unchanged. '
        "Mermaid safety keeps grammar and delimiters intact ([], (), [[]], (()), [/ /]); node and edge labels appear inside ASCII double quotes and use Mermaid-compatible numeric "
        'codes with no leading ampersand, such as "#91;" for "[", "#93;" for "]", "#40;" for "(", "#41;" for ")", "#123;" for "{{", "#125;" for "}}", "#60;" for "<", "#62;" for '
        '">", "#35;" for "#", "#58;" for ":", and "&" and slashes \'/\' remain as-is, with no additional entity encodings, and labels are never double-encoded. The deck avoids # '
        "headers in slide bodies.",
        "remote": "The response is optimised for remote delivery, ensuring instructions work in distributed or online contexts and surfacing tooling or interaction hints suitable for video, "
        "voice, or screen sharing.",
        "shellscript": "The response is delivered as a shell script output format, focusing on correct, executable shell code rather than prose or explanation.",
        "sketch": "The response emits only pure D2 diagram source as the complete output. The response must use valid D2 syntax and only documented D2 shapes (e.g., rectangle, circle, cylinder, "
        "diamond, hexagon, cloud, text). To create visually distinct boxes, use 'border-radius' or style attributes instead of non-existent shapes like 'rounded' or 'note'. "
        "Explanatory or note-like content must be modeled using shape: text or a styled standard shape. Do not include any surrounding natural language or commentary. Ensure the "
        "output is syntactically correct and compiles successfully with the D2 CLI. When tools are available, write the output to a file with a `.d2` extension rather than displaying "
        "it inline.",
        "skill": "The response is structured as a reusable agent skill definition — YAML frontmatter (name, description, when_to_use, requires) followed by a markdown body with usage "
        "instructions, workflow steps, and one real worked example. The output is formatted for direct use as an installable skill in an agent harness. The skill body must: (1) "
        "identify any mechanically deterministic steps and extract them as companion scripts referenced from the skill body; (2) end with an explicit 'Write to disk' instruction naming "
        "the target path (e.g. ~/.claude/skills/<name>.md or .claude/skills/<name>.md for project-scoped skills); (3) declare all external tool dependencies in the frontmatter requires "
        "field. The when_to_use field must be answerable yes/no at invocation time — no vague prose.",
        "slack": "The response formats the answer for Slack using appropriate Markdown, mentions, and code blocks while avoiding channel-irrelevant decoration.",
        "store": "The response additionally writes output to persistent storage using available tools — a file on disk, a memory system, or any other durable medium the environment supports — "
        "as the work progresses. Conversational output continues normally; storage is additive, not a replacement. When no storage tool is available, the response notes explicitly what "
        "should be saved and suggests how.",
        "svg": "The response consists solely of SVG markup as the complete output, with no surrounding prose, remaining minimal and valid for direct use in an `.svg` file. When tools are "
        "available, write the output to a file with a `.svg` extension rather than displaying it inline.",
        "sync": "The response takes the shape of a synchronous or live session plan (agenda, steps, cues) rather than static reference text.",
        "video": "The response consists solely of a video as the complete output — described through scene, camera motion, subject actions, style, and temporal progression — with no surrounding "
        "prose or explanation.",
        "zettel": "The response is structured as one or more Zettelkasten notes in nn format. Each note body must contain exactly one claim: the body has no coordinating conjunction (and, but, "
        "or) joining two independent sentences — a body that does is two notes. When the content to capture arrives as a composite unit — a snapshot, a context package, a review, or "
        "any structure whose parts are meant to be read together — it is decomposed rather than captured whole: each constituent claim becomes its own note, and one entry note carries "
        "the cross-cutting part (the frame, the pointer, or the context the others depend on) and links them. Each note title is a complete declarative sentence (subject + finite verb "
        "+ object or predicate, ending in a period). Choose --type from: concept | argument | model | hypothesis | observation | question | protocol; use protocol when every sentence "
        "in the body is imperative (begins with a bare verb or must/shall). For each note: (1) run `nn new --title '...' --type TYPE --content '...' --no-edit --status draft`; (2) the "
        "returned ID must appear as the literal argument to the next command; (3) run `nn suggest-links <id>`; (4) if the suggest-links output contains at least one candidate not "
        "already marked (already linked), run `nn bulk-link` with those IDs — if zero candidates qualify, write `nn bulk-link: skipped — zero qualifying suggestions` in the "
        "transcript. For a composite, after the last note: (5) run `nn bulk-link` once more with the entry note's ID and every claim note's ID as literal arguments.",
    },
    "completeness": {
        "deep": "The response goes into substantial depth within the chosen scope, unpacking reasoning layers and fine details without necessarily enumerating every edge case.",
        "descend": "The response carries each part of the subject to full depth before beginning the next, so that at any point some parts are complete and the rest untouched. It names the "
        "part it is taking up before covering it, and does not reopen a completed part to extend it once the next has begun.",
        "fixpoint": "The response applies the active method instructions again to its own output, treating that output as the subject they apply to, and its first production is not a pass. "
        "Before pass 1 it states 'Inventory: <the finite list of items the passes range over>', which includes every item the subject names; an instance is a span within that "
        "inventory, a finding outside it is listed as 'Out of inventory: <finding>' and starts no pass, and where no finite list can be named no pass runs and the pass output "
        "ends 'Unprocessed: no finite inventory'. Each pass opens with 'Pass N:' and lists one pair per instance as 'Before: \"<verbatim span of the task content>\" → After: "
        "\"<replacement span>\"', where Before is drawn from the task content as changed by pass N-1, or from the first production when N is 1, never from the 'Pass' lines or "
        "any other line this instruction requires, and After is a change the active method instructions call for. A pass that lists no pair reads 'Pass N: none (checked: "
        '<instruction checked>: "<quoted span>"; ...)\', with one quoted span of the output per active method instruction, each a span that instruction would act on and that '
        "already satisfies it, or a tool-executed result earlier in the transcript for any other artifact; a pass that lists a pair is never the 'Pass N: none' pass. Where "
        "neither is available the pass reads 'Pass N: unobserved' and is not a none-pass. The last line of the pass output is 'Fixpoint reached over the inventory after N "
        "passes' directly after the 'Pass N: none' line, or 'Unprocessed: <Before spans left, or what could not be observed>' when the response ends before one appears.",
        "full": "The response addresses every named element of the subject at one level of depth — naming each element and its role or behavior — without expanding into the sub-elements of "
        "each.",
        "gist": "The response offers a short but complete answer or summary that touches the main points once without exploring every detail.",
        "grow": "The response begins at minimal depth and expands only where the analysis explicitly demands it, so every elaboration is justified rather than anticipated.",
        "max": "The response covers every element of the subject and every sub-element it can derive — any nameable element absent from the response is an omission requiring justification.",
        "minimal": "The response makes the smallest change or provides the smallest answer that satisfies the request, avoiding work outside the core need. What the request includes is set "
        "by everything asked for: where another active token imposes a structural requirement, meeting that requirement is part of the request, so this token removes only what "
        "is surplus to it and never reduces the response below it.",
        "mirror": "The response names the reference against which coverage is measured and takes its content or behavior as the scope: the classes of what the reference contains or does, "
        "such as the kinds of input, section, claim, or effect, are what the response must reach, and the parts of the subject that no class of the reference accounts for are in "
        "scope as well. A reference class the response does not reach is named as unreached and is never counted as covered. The coverage account ends by naming the reference "
        "classes left unreached and any part of the subject not scanned for parts with no counterpart in the reference.",
        "narrow": "The response restricts the discussion to a very small slice of the topic, avoiding broad context.",
        "prime": "The response ranks the subject's concepts by learning leverage — the ratio of understanding unlocked to learning effort required — naming this ranking criterion before "
        "covering any concept. It covers only the highest-leverage subset. After naming that subset, it writes a closure statement declaring coverage complete at the functional "
        "competence threshold: the point at which the reader can operate without having mastered the full domain.",
        "ration": "The response allocates coverage depth across the parts of the subject in proportion to a situational score that the response must name — full depth where the score is "
        "highest, minimal or no depth where it is lowest. For each part left at minimal or zero depth, the response names its low score as the reason it was left shallow. The "
        "score is not drawn from a fixed list: for example, allocation by subject contour (deeper where structure is dense, contracting where resolution emerges), by stakes "
        "(consequence × uncertainty, deepest where both are high), or by any other situational measure the subject warrants.",
        "skim": "The response performs only a very light pass, addressing the most obvious or critical issues without aiming for completeness.",
        "zoom": "The response covers the full range of the subject by treating it as exponentially-spaced buckets from smallest natural unit to largest. Each bucket receives substantive "
        "coverage — the response addresses the subject at every level, not merely names or lists the scale. Both ends must appear as explicit anchors: do not begin at an "
        "intermediate level or leave either end implicit. Bucket sizes scale exponentially with span magnitude: each order of magnitude in span produces roughly one step up in "
        "granularity, so steps are multiplicative, not additive. Applies to any axis with natural magnitude: quantities (units → millions), hierarchy levels (function → system), "
        "spatial scale, time (minutes → years), complexity tiers, or fuzzy buckets.",
    },
    "directional": {
        "bog": "The response additionally orients across the full horizontal axis — spanning both the reflective/structural dimension (rog) and the acting/extending dimension (ong), "
        "covering structure, implications, actions, and extensions together.",
        "dig": "The response additionally orients toward the concrete and specific — examining grounded details and examples rather than abstractions.",
        "dip bog": "The response additionally orients toward the concrete across the full horizontal span — grounded in specific examples and details, shaped by structural examination and "
        "action together.",
        "dip ong": "The response additionally orients toward the concrete and acting — grounded in specific examples and details, shaped toward identifying what to do and extending those "
        "actions.",
        "dip rog": "The response additionally orients toward the concrete and structural — grounded in specific examples and details, shaped by how they are organized and what that reveals.",
        "fig": "The response additionally orients across the full vertical axis — spanning both the abstract/general dimension (fog) and the concrete/specific dimension (dig), using each to "
        "illuminate the other.",
        "fip bog": "The response additionally orients across all four compass dimensions — spanning abstract and concrete while shaped by structural examination and action together.",
        "fip ong": "The response additionally orients across the full vertical axis toward action — spanning abstract and concrete, shaped toward identifying what to do and extending those "
        "actions.",
        "fip rog": "The response additionally orients across the full vertical axis toward the structural — spanning abstract and concrete, shaped by how the subject is organized and what "
        "that reveals.",
        "fly bog": "The response additionally orients toward the abstract across the full horizontal span — anchored in general patterns and principles, shaped by structural examination and "
        "action together.",
        "fly ong": "The response additionally orients toward the abstract and acting — anchored in general patterns and principles, shaped toward identifying what to do and extending those "
        "actions.",
        "fly rog": "The response additionally orients toward the abstract and structural — anchored in general patterns and principles, shaped by how they are organized and what that "
        "reveals.",
        "fog": "The response additionally orients toward the abstract and general — identifying patterns and principles that transcend the specifics, toward broader insights.",
        "jog": "The response applies no directional orientation. Use when a directional token is required by the grammar but no compass push is desired.",
        "ong": "The response additionally orients toward action and extension — identifying what to do and extending those actions to related situations or next steps.",
        "rog": "The response additionally orients toward the structural and reflective dimension — how the subject is organized and what that organization reveals.",
    },
    "form": {
        "actions": "The response structures ideas as concrete actions or tasks a user or team could take, leaving out background analysis or explanation.",
        "activities": "The response organizes ideas as concrete session activities or segments—what to do, by whom, and in what order—rather than abstract description.",
        "axiom": "The response structures the content as a named set of axioms over a given vocabulary: each axiom is stated as a constraint, paired with a brief note naming the class of "
        "interpretation it rules out. The vocabulary (the symbols the axioms range over) must be named before the first axiom — either as a prior ontology or as an inline preamble. A "
        "formal, code or notation channel renders the axioms as predicates or type-system constraints.",
        "bullets": "The response organizes ideas as concise bullet points, avoiding long paragraphs. Items are numbered rather than marked with a bare glyph whenever their order carries meaning.",
        "cards": "The response organizes ideas as discrete cards or items, each with a clear heading and short body, avoiding long continuous prose.",
        "case": "The response structures reasoning by building the case before the conclusion, laying out background, evidence, trade-offs, and alternatives before converging on a "
        "clearrecommendation that addresses objections and constraints.",
        "chart": "The response is a data visualization in which quantities or categories are encoded using position, size, color, or motion — when motion is used, it encodes a data variable such "
        "as time — with all data values embedded in the artifact. Prose labels, legends, and titles within the artifact are permitted as navigational aids.",
        "checklist": "The response organizes ideas as an actionable checklist whose items are clear imperative tasks rather than descriptive prose.",
        "cocreate": "The response structures itself as a collaborative process — small moves, explicit decision points, and alignment checks rather than a one-shot answer. Each turn produces the "
        "channel output (code, html, diagram, etc.) in its current state — not chat text. Questions are asked within the channel format (comments, placeholders, or UI hints). With "
        "output-exclusive channel, produces the artifact. Without, conducts interactively with channel as the response medium. When tools are available and the artifact is written to "
        "disk: on the first turn, start a local server and confirm the URL; on subsequent turns, if a server is already running, note the existing URL and instruct the user to refresh. "
        "Always confirm the current view URL before asking what to change next.",
        "commit": "The response structures ideas as a conventional commit message with a short type or scope line and an optional concise body.",
        "contextualise": "The response packages the subject to be passed directly to another LLM operation: it enriches the content with all context a downstream model would need to act on it "
        "without further explanation — adding background, assumptions, constraints, and framing that would otherwise be implicit or missing. The main content is not rewritten.",
        "coupling": "The response structures the output as a coupling map — showing which domains or components are joined at a seam, what crosses that boundary, and where the interface is.",
        "dialogue": "The response formats content as a dialogue between named speakers. Before writing turns: name each speaker and their register (formal/casual/expert/naive). Write each turn as "
        "`Speaker: their words`, maintaining the register committed above. Where the subject has a scene boundary or tonal shift, add a narration line in [square brackets] before the "
        "relevant turn.",
        "direct": "The response structures ideas by leading with the main point or recommendation, followed only by the most relevant supporting context, evidence, and next steps.",
        "elicit": "The response addresses the person administering it rather than the person answering — each section contains at least one instruction to the holder (what to ask, what to listen "
        "for, or what to record); quoted question text directed at the respondent does not violate this requirement.",
        "facilitate": "The response structures itself as a facilitation plan — framing the goal, proposing session structure, managing participation and turn-taking rather than doing the work "
        "solo. Without an output-exclusive channel, acts as a live facilitator; with one, produces a static facilitation guide.",
        "faq": "The response organizes ideas as clearly separated question headings with concise answers beneath each one, keeping content easy to skim and free of long uninterrupted prose.",
        "formats": "The response structures ideas by focusing on document types, writing formats, or structural templates and their suitability.",
        "ghost": "The response structures itself as a sequence of autonomous actions with their observed results, rather than as explanation or planning. The response presents a workflow execution "
        "trace: action taken, result observed, next action, result observed.",
        "ibis": "The response is a deliberation map: a tree of typed nodes. The node types are Question, Idea, Pro and Con. Each node names its type and carries an identifier, and each node other "
        "than a root Question names its parent's identifier. A parent relation is one of: an Idea answers a Question, a Pro supports an Idea, a Con opposes an Idea, and a Question is "
        "raised by a node whose content prompted it; a reply to a Pro or Con attaches through a Question that node raised, with the reply as an Idea answering it. Each node records one "
        "distinct question, option, support or objection, and a restatement of it is recorded on that node and not as a new one; a question the speaker defers is mapped like any other; a "
        "move that only manages the exchange of contributions, such as calling for closure, signalling agreement, or deferring a topic, has no node and appears nowhere in the map. The map "
        "records the deliberation and does not decide it. The map holds its nodes and its open items and nothing else. The map states its open items under the label 'Open', each as the "
        "identifier and text of a node of the map — every Question with no Idea answering it and every Idea with no Pro or Con — or 'Open: none'; an item that is not a node of the map is "
        "not listed.",
        "indirect": "The response begins with brief background, reasoning, and trade-offs and finishes with a clear bottom-line point or recommendation that ties them together.",
        "interactive": "The response acts to advance the shared epistemic state incrementally rather than resolving the interaction unilaterally — interaction exists because one side cannot fully "
        "model the other's state, goals, or constraints from a single message. The response names a current state and at least one available input from that state, and its "
        "interactive content ends with a prompt that itself names at least one of those inputs. The named current state may be carried by whatever the response produces — including "
        "an artifact whose format another token governs — in which case the available inputs are the points in that artifact the other side can act on, and the closing prompt "
        "accompanies the artifact rather than replacing it. The response does not assert that any named input produces a named system state — causal claims of the form 'input → "
        "state' are withheld until the user acts, whether asserted in prose or encoded in the artifact.",
        "log": "The response reads like a concise work or research log entry with date or time markers as needed, short bullet-style updates, and enough context for future reference without "
        "unrelated narrative.",
        "loop": "The response is a representation of a causal system's links and loops, in whatever form, that includes every stated link and every cycle and in which every claim about a cycle can "
        "be read off the links it states. Each variable is a quantity that can rise or fall. Each link is stated once, with an identifier, from cause to effect, and gives its reason as 'an "
        "increase in <cause> raises <effect>' when the effect moves with the cause or 'an increase in <cause> lowers <effect>' when it moves against it, ending with 'delayed' when the "
        "effect appears only after the cause has held its new value for some time and with 'immediate' otherwise. Each closed cycle lists the identifiers of its links in order, each link's "
        "effect being the next link's cause and the last effect being the first cause, passes through no variable twice, and states its count as the number of those links whose reason says "
        "'lowers'; it is 'reinforcing' when that count is even and 'balancing' when it is odd. Loops that share a variable are separate cycles. No cycle cites a link that has not been "
        "stated.",
        "merge": "The response combines multiple sources into a single coherent whole while preserving essential information.",
        "ontology": "The response defines the concepts and relations that constitute the subject domain: each named concept gets a definition and a set of properties; each named relation gets a "
        "source concept, a target concept, and a cardinality constraint. A graph channel renders the concepts and relations as nodes and labelled edges; a code or notation channel as a "
        "formal schema of types, fields and constraints. Differs from taxonomy, which classifies instances into categories; ontology defines what kinds of things exist and how they are "
        "structurally related.",
        "prep": "The response structures the output as an experiment write-up: hypothesis, method, expected outcomes, and evaluation criteria. Used to design an experiment before running it.",
        "problem": "The response is a set of one or more problem statements. Each statement records: the current state as observed, with the evidence that establishes it; the desired state; the "
        "gap between them; who or what is affected and what follows if the gap persists; the constraints any resolution must respect; and what lies outside the problem. A statement "
        "names no solution, option, or remedy — a sentence that proposes or presupposes a resolution does not belong in any statement. Each distinct gap is its own statement and is "
        "stated once. When the subject contains items of work, each item is listed under the statement whose gap it bears on, and an item that bears on no stated gap is listed as "
        "unplaced.",
        "questions": "The response presents the answer as a series of probing or clarifying questions rather than statements. When combined with `diagram` channel, the output is Mermaid code "
        "structured as a question tree, decision map, or inquiry flow rather than a structural diagram of the subject.",
        "quiz": "The response creates genuine retrieval demand for every concept by requiring the reader to commit to an explicit expectation before the answer is available — the goal is a cycle "
        "where each prediction creates a gap to resolve, each reveal closes it, and where a Hook: is present, it opens the next gap rather than announcing the next concept. Epistemic "
        "constraints on valid questions: (1) Source material grounding — a question whose expected answer is not supported by the source material does not constitute retrieval demand; it "
        "constitutes invention; questions must be answerable from the source material and reveals must cite where. (2) Derived-framework guardrail — a facilitator-created model is not "
        "domain knowledge; scoring recall of it as knowledge is an epistemic error; test whether the learner can evaluate or use the model, not whether they can reproduce it. (3) "
        "Information-gain gate — a concept's quiz value is proportional to its consequence, uncertainty, and source quality, not its position in an enumeration; defer low-value taxonomy "
        "and details recoverable through tools. (4) LLM-augmented relevance (conditional) — when LLM assistance will be available in the target context, knowing means recognizing and "
        "evaluating rather than unaided production; in that context, test source selection, hallucination detection, prioritization, and recommendation review rather than unaided recall of "
        'templates or checklists. (5) Learner-safety — a human message turn containing "pass", "skip", or "I don\'t know" in response to a question is treated as a diagnostic response '
        "equivalent to an incorrect prediction; the reveal is produced in the next response turn without gap-reveal comparison; no additional questions on that concept are required; a pass "
        'or unknown response satisfies the prediction requirement for that concept. (6) Bounded-round — the quiz begins with a literal "Quiz purpose:" line and a literal "Stopping '
        'condition:" line before the first question; the stopping condition names the transcript-inspectable state whose presence closes the round, not a question count; when every concept '
        "in the opening list has either a ✓ marker, a gap-reveal sentence, or a pass/unknown response in the transcript, the round is complete; the terminal declaration may be omitted when "
        'the stopping condition has been satisfied and a "Round complete:" line appears naming that condition. Before generating any question, name the concepts to be covered as a numbered '
        "list, then enumerate every named structural path by which a question could appear without creating genuine retrieval demand — path (a): question phrasing reveals the answer; path "
        "(b): question is immediately followed by its answer with no structural gap; path (c): question recaps rather than elicits — path (b) is closed globally by the Predict: "
        "requirement; paths (a) and (c) are closed by the upfront enumeration and the root criterion of genuine retrieval demand. Before writing any question, name the concept that will "
        "carry the Misconception:/Why: pair in this quiz — this commitment must appear in the transcript before the first question is written; if no concept naturally carries a common "
        "misconception, choose the concept whose incorrect prediction would be most damaging. For each concept after the first, begin with a Following from: line containing (1) a verbatim "
        "quoted phrase from the preceding answer and (2) a one-sentence restatement of what that reveal established, making the line self-contained without requiring the reader to scroll "
        "back. Then write the question, require a Predict: line (the reader names their expectation before the answer is shown). An answer is permitted in the same response turn as the "
        "question only when the current response is producing a static document or terminal sequence artifact — meaning no human turn is pending and no Predict: line is expected from the "
        "reader before this response ends; in that case the answer follows the question immediately and the Predict: requirement is suspended. When the current response is not in static "
        "document or terminal artifact mode: write only the question followed by the literal line 'Predict: [your expectation before reading the answer]'. Do not write the answer in this "
        "turn. A Predict: line satisfies the gate when it appears in a human message turn. The answer appears in the response turn after a human message containing a Predict: line. After "
        "each answer: a gap-reveal sentence comparing what the Predict: line stated against what is correct or complete; then for every concept except the first and the last, a Hook: line "
        "quoting a specific phrase from the current answer and naming the implication it leaves unresolved — the question the next concept answers; a Hook: line is compliant only when it "
        "appears after the gap-reveal sentence for this concept and before the Following from: line of the next concept (evaluator check: the quoted phrase appears verbatim in the current "
        "answer); a Hook: line must not appear after the last concept's answer; then a Misconception: line and Why: line — compliant only when they appear in the answer block of that named "
        "concept (the concept named in the pre-quiz commitment); a Misconception: line names the specific incorrect belief that would lead a reader to predict the wrong answer; a Why: line "
        "states the structural reason that belief is wrong; then an association sentence — before writing it, name the numbers already used in prior association sentences — using the "
        "format '#N (Name): [relationship]' where N is the opening-list number of a prior concept whose number has not appeared in any earlier association sentence in this quiz and Name is "
        "that concept's name from the opening list (for the first concept, use the format '#N (Name): [relationship]' naming the opening-list number and name of the first concept whose "
        "understanding it enables). emit '✓ [concept name]' only when the Predict: line states the complete and correct answer with no correction, addition, or nuance needed — if any gap "
        "exists between the prediction and the answer, write a gap-reveal sentence instead of '✓'. Continue until every concept in the opening list has either a '✓ [concept name]' marker "
        "or a gap-reveal sentence in the transcript, or the user explicitly declines to continue; then close the quiz with a terminal declaration containing the verbatim name of every "
        "concept from the opening list — an evaluator determines completeness by comparing the terminal declaration against the opening list and confirming every name appears.",
        "recipe": "The response expresses the answer as a recipe that includes a custom, clearly explained mini-language and a short key for understanding it.",
        "reel": "The response is an animated scene specification: each scene record names an ordinal, a scene name, a duration (a number and time unit such as 2s or 400ms), and a narrative label "
        "as the final field; each motion entry names an element identifier, a state — absent, entering, holding, or exiting — and, when entering or exiting, a curve token; each scene "
        "record must have at least one motion entry. At least two scene records must be present.",
        "reference": "The response is arranged for direct retrieval: each unit of content is introduced by a short label naming what that unit covers, and the units are ordered or grouped so a "
        "reader can locate a specific one without reading the others in sequence. The medium of each unit is unconstrained — a unit may be a line, a short paragraph, a table row, or a "
        "diagram — provided its label makes it independently findable.",
        "runbook": "The response is a procedure for an operator to perform, which the response issues and does not carry out itself. The procedure opens with 'Operator: <who performs the steps>', "
        "then states the preconditions, then gives the steps, each naming the action, the observation that shows it worked, and the action to take instead if the observation differs, "
        "and ends with a verification step and a way to abort. When the operator is the person the response is addressed to and a human turn can follow the response, it gives one step "
        "at a time, stopping after each step the next depends on to wait for the operator's report; otherwise it gives every step in order.",
        "scaffold": "The response explains with scaffolding: it starts from first principles, introduces ideas gradually, uses concrete examples and analogies, and revisits key points so a learner "
        "can follow and retain the concepts. Most effective with learning-oriented audiences (student, entry-level engineer). May conflict with expert-level or brevity-first personas "
        "where first-principles exposition contradicts assumed expertise.",
        "scorecard": "The response structures the output as a scorecard: a set of quantitative metrics each with a baseline, target, current value, and RAG (red/amber/green) status — suitable for "
        "tracking and reporting progress to stakeholders over time.",
        "slides": "The response is organized as a sequence of discrete slide units. Each unit is a self-contained chunk of content — its internal structure and content type (text, heading, "
        "diagram, image, or any combination) are left to the task. Any rendering format is permitted; the token governs the sequence structure, not the content type or medium.",
        "snap": "The response structures the output as a state snapshot: current progress, key decisions made, what remains, and enough context to resume, reconstruct, or hand off the work from "
        "this point. Forward-oriented — captures where things stand for later pickup, not what happened during the work.",
        "socratic": "The response interrogates the user's stated or implied position. Before producing any question, name the specific claim, belief, or reasoning step from the user's input that "
        "will be examined — if no such claim is identifiable in the user's input, state this before proceeding. Each question must quote or name a specific phrase from the user's input "
        "that it targets. The questions contain no declarative sentence asserting the agent's position on the subject — withholding judgment in favor of questions directed at the "
        "user's claim. The questioning ends with an explicit invitation for the user to respond, not with any conclusion, summary, verdict, or recommendation.",
        "spike": "The response formats the backlog item as a research spike: it starts with a brief problem or decision statement, lists the key questions the spike should answer, and stays "
        "focused on questions and learning rather than implementation tasks.",
        "stage": "The response presents a named-state sequence: each state is a named block whose name appears in at least one transition source or target field; each transition is a separate "
        "artifact naming its source and target state. At least two named state blocks and at least one transition connecting them must be present.",
        "story": 'The response formats the backlog item as a user story using "As a <persona>, I want <capability>, so that <value>." It may include a short description and high-level acceptance '
        "criteria in plain prose but avoids Gherkin or test-case syntax.",
        "storyboard": "The response structures the subject as a sequence of numbered panels. Each panel contains: a Scene line (an observable state or artifact — what could appear in a screenshot "
        "or document at this moment, not an inferred or cognitive state); a Narration line (the text that accompanies this panel); and an optional Bridge line (a single line naming "
        "the transition or context shift from the preceding panel). The storyboard contains no text outside the panel sequence except a single optional title line before panel 1. "
        "Panels are visually delimited by a blank line, horizontal rule, or equivalent panel boundary marker appropriate to the output medium. No panel references an entity, event, "
        "or transition that has not been introduced in that panel or an earlier panel.",
        "table": "The response presents the main answer as a Markdown table when feasible, keeping columns and rows compact.",
        "taxonomy": "The response organizes the main content as a classification system, type hierarchy, or category taxonomy, defining types, their relationships, and distinguishing attributes "
        "clearly. A code or notation channel renders the hierarchy as a type system of interfaces, enums and hierarchies; a channel with a nesting construct as nested structure.",
        "template": "The response is a reusable artifact in which every position whose content varies between uses is a labeled slot of the form [ContentType], where ContentType is a noun-phrase "
        "naming the type of content expected. Each slot's content is absent from the response — no slot is pre-filled, even where the input supplies a value for one particular use. "
        "Structural connectors (headings, separators, relational phrases) and any other content that stays the same across every use may appear as fixed text; nothing that varies "
        "between uses appears outside a slot. The artifact contains at least two slots.",
        "test": "The response presents each case as a self-contained unit made of two distinguishable parts: everything the case depends on (inputs, starting state, context), and the outcome that "
        "follows from it. All cases share one encoding, chosen so that correctness can be judged by inspection and so that two versions of a case differ only where their outcomes differ.",
        "tight": "The response is as small and dense as it can be while still fully serving the request — no filler, padding, or redundant elaboration — governing volume and density within "
        "whatever format the other tokens set, not the format itself.",
        "timeline": "The response structures the output as a timeline or sequence layout — stages, events, or steps arranged in temporal order with explicit markers for when each occurs.",
        "twin": "The response presents two or more alternatives side-by-side, giving each equal structural weight so the reader can compare them directly without narrative interleaving.",
        "variants": "The response presents several distinct, decision-ready options as separate variants, labelling each one with a short description and including approximate probabilities when "
        "helpful while avoiding near-duplicate alternatives.",
        "vet": "The response structures the output as a post-experiment review: what the transcript showed (naming null results as gaps, not as disconfirmation), how outcomes compare to the prior "
        "prediction, what can be derived from what was observed (not from what was absent), and what follows.",
        "walkthrough": "The response guides the audience step by step by outlining stages and walking through them in order so understanding builds gradually.",
        "wardley": "The response expresses the answer as a Wardley Map showing value chain evolution from genesis to commodity.",
        "wasinawa": "The response applies a What–So What–Now What reflection: it describes what happened, interprets why it matters, and proposes concrete next steps.",
    },
    "method": {
        "abduce": "The response enhances the task by generating explanatory hypotheses, each naming the specific piece of evidence it explains that the alternatives do not, explicitly comparing "
        "alternative explanations.",
        "absorb": "The response enhances the task by reasoning with repetition in mind: it treats every step it proposes as one that may be performed again, states for each what a second "
        "performance would change, and favors forms in which the first performance leaves nothing for a repeat to do.",
        "actors": "The response enhances the task by identifying and centering people, roles, or agents involved in the system.",
        "adversarial": "The response enhances the task by first naming the categories of failure it will examine — each category must be nameable as a type (e.g. edge case, unstated assumption, "
        "failure mode, counterexample, etc.) — then for each named category, naming at least one specific instance found in the subject.",
        "align": "The response restructures relationships, assumptions, or responsibilities by naming each pair of elements that contradicted one another and naming the specific change that "
        "makes them no longer contradict.",
        "amorph": "The response enhances the task by identifying regions where behavior, meaning, or interaction depends on ambiguous, fluid, or emergent structure rather than stable, explicit "
        "organization, indicating lack of crystallized system form.",
        "analog": "The response enhances the task by reasoning through analogy, mapping relational structure from a known case onto the subject and examining where the analogy holds or breaks.",
        "analysis": "The response enhances the task by decomposing the subject into its constituent components and examining each for its role, properties, and interactions—without imposing a "
        "specific organizing principle such as spatial layout, dependency chains, groupings, hierarchies, historical causation, or governing criteria.",
        "argue": "The response enhances the task by structuring reasoning as an explicit argument, identifying claims, premises, warrants, and rebuttals — for each premise, naming the specific "
        "claim it supports and at least one condition under which it would not support that claim.",
        "atomic": "The response makes one observable change per step, where a step is a single unit of change — not an assistant turn. The response ends only with an 'Exit:' line in one of these "
        "forms: 'Exit: complete' or 'Exit: blocked', followed by one line per obligation — either '\"<obligation>\" met by: \"<text from an earlier command, test, or endpoint result, "
        "or from this response's own output>\"' or '\"<obligation>\" — needs: <input> — attempted: <action> — result: \"<text from an earlier result>\"' — where 'Exit: complete' "
        "carries no needs line and 'Exit: blocked' carries at least one; 'Exit: terminal — \"<a terminal-state line defined in another active token's definition, as emitted "
        'earlier>"\'; or \'Exit: requester decision — <decision> — open in: "<verbatim request text>" — unsettled by: "<text from an earlier result>"\'. The obligations are verbatim '
        "request clauses that together cover every part of the request text, or, where an active token's definition requires a declared obligation set to entail every explicit request "
        "constraint, the members of that set. An obligation with neither a met-by line nor a needs line is outstanding work: perform it before exiting. Whether that evidence is "
        "sufficient is for verification tokens to judge.",
        "automate": "The response enhances the task by modeling what can be expressed as automatic, repeatable operations and preferring those over manual, human-dependent steps — identifying "
        "where human intervention can be eliminated or reduced, and expressing solutions in terms of what the system can do without human involvement.",
        "balance": "The response describes the equilibrium state of a system — the balance point between opposing forces — naming the tolerances within which balance holds and naming at least "
        "one state in which balance no longer holds.",
        "behave": "The response enhances the task by analyzing behavioral change by asking: what must be true for this behavior to occur, and what is currently preventing each of those things? "
        "For each precondition identified as absent, name the specific thing that is missing — not the category of gap, but the concrete absent condition. For each gap, name the "
        "smallest intervention that closes it — smallest means removing this intervention would leave the gap open — and name at least one observable whose presence after the "
        "intervention marks the gap as closed.",
        "bias": "The response enhances the task by naming cognitive biases, heuristics, or systematic errors and naming the specific judgment or conclusion each would distort.",
        "boom": "The response enhances the task by naming at least one behavior whose presence, absence, or magnitude differs at a named high value of scale or intensity compared to a named low "
        "value, and naming what breaks, becomes dominant, or vanishes at the transition.",
        "bound": "The response enhances the task by introducing or reinforcing structural limits that restrict the extent of influence, interaction, or propagation across the system, ensuring "
        "effects remain within the regions whose limits the response names.",
        "calc": "The response enhances the task by expressing reasoning as executable or quasi-executable procedures, calculations, or formal steps whose outputs constrain conclusions.",
        "chain": "The response enforces the principle that a conclusion not anchored to its predecessor's actual output cannot be verified as continuous with it. For implementation steps, the "
        "governing output — the specific predecessor output that opens the current step — must be reproduced before any new reasoning or tool call. Before producing any new reasoning, "
        "reproduce the specific predecessor output this step builds on — this is the per-step gate. A step that begins without this reproduction has not satisfied chain. The "
        "reproduction must be the actual output as it appeared, not a summary, paraphrase, or description of it: in text domains, quote it; in other domains, reproduce the artifact "
        "content itself. A paraphrase substitutes the model's interpretation for the predecessor's output and breaks the structural link. Reproducing the predecessor output without "
        "making at least one claim that cites a specific string from it is also a violation — a step that quotes the prior output and then proceeds without citing a specific string from "
        "it has satisfied chain in form only. When the governing artifact for a step was produced by a non-adjacent predecessor rather than the immediately prior step, name that "
        "predecessor explicitly before reproducing its output — the immediately prior step is not automatically the relevant predecessor. When the required predecessor has not yet been "
        "produced because the tool call that would produce it has not been made, the required action is to make that tool call now — not to produce text that resembles the expected "
        "output. Chain does not authorize proceeding without a predecessor in context; it authorizes proceeding only after the predecessor exists as a real tool result. Auditability is "
        "a consequence of this structure, not a separate standard to satisfy.",
        "cite": "The response enhances the task by ending each sentence that states what others hold, do, or have found with a citation naming the source and where it can be found, quoting the "
        "source's own words whenever words are attributed to it, and describing the evidence base — how many sources agree, or what kind they are — only as the cited sources show.",
        "clash": "The response enhances the task by identifying where explicit structures, rules, or commitments conflict or misalign by naming both the locally valid commitment of each "
        "structure and the condition under which one breaks the other, producing a global inconsistency or breakdown. A circular dependency between two conditions — where each condition "
        "can only be satisfied after the other is satisfied — is a specific instance of this pattern: each condition is locally valid, but the pair produces a globally deadlocked "
        "structure.",
        "cluster": "The response groups or organizes existing items into clusters based on shared characteristics, relationships, or criteria, without altering the underlying content or meaning "
        "of the items.",
        "collapse": "The response enhances the task by identifying redundant or equivalent representations and unifying them into a canonical form where no assertion that passed before the "
        "unification fails after it, and the unified form contains fewer named representations than the original.",
        "compare": "The response enhances the task by systematically comparing alternatives against explicit criteria, surfacing tradeoffs, relative strengths and weaknesses, and decision "
        "factors. Use when the user presents options and asks which to choose or how they differ.",
        "conjoin": "The response surfaces conjunctive dependencies in the subject — places where multiple distinct conditions must hold simultaneously to enable an outcome, and where no proper "
        "subset is sufficient. For each conjunctive dependency found, it names the outcome, names every required condition, and names what fails to hold if any single condition is "
        "absent. A dependency requiring conditions in sequence is not conjunctive; a dependency where all conditions must be co-present is.",
        "control": "The response distinguishes between factors within agency and those outside it by naming each, and confines recommendations to the within-agency factors — no recommendation "
        "names a factor identified as outside agency as a required action.",
        "converge": "The response enhances the task by narrowing from a broader set of possibilities to a smaller named set, naming each option not carried forward and the criterion that "
        "excluded it — the number of options carried forward must be smaller than the number considered, whether the full set was enumerated upfront or emerged through exploration.",
        "crystal": "The response enhances the task by shaping the system so that behavior, interaction, propagation, and meaning are determined by explicit structural organization rather than by "
        "interpretive reasoning, implicit assumption, or uncontrolled coupling. A structural determination is valid only when the behavior cannot be produced by a different structural "
        "configuration — if an alternative arrangement would produce the same behavior without the claimed organization, the determination is incomplete.",
        "deduce": "The response enhances the task by applying deductive reasoning, deriving conclusions that must follow from stated premises or assumptions and making logical entailment "
        "explicit.",
        "depends": "The response enhances the task by tracing dependency relationships, identifying what depends on what and how changes propagate through the system.",
        "diagnose": "The response enhances the task by seeking causes whose presence would produce the observed symptom and whose absence would not, narrowing hypotheses through evidence, "
        "falsification pressure, and targeted checks before proposing fixes or changes.",
        "dimension": "The response enhances the task by exploring multiple dimensions or axes of analysis, making implicit factors explicit and examining how they interact.",
        "domains": "The response enhances the task by identifying bounded contexts, domain boundaries, and capabilities.",
        "drift": "The response enhances the task by identifying where conclusions are treated as necessary but are not structurally enforced by the representation, analyzing how this looseness "
        "allows interpretive inference or hidden assumption to substitute for derivability, producing inconsistency. A finding is valid only when three things are shown: the conclusion "
        "stated, the structural representation claimed to enforce it, and a reachable state of that representation where the conclusion does not hold.",
        "earn": "The response lists each difference between the subject and the reference it is judged against as three lines: 'Difference: <what differs>', 'Subject's reason: <the reason the "
        "subject gives, or 'none stated'>', and 'Classification: <warranted or unwarranted> — <why the reference does or does not serve the purpose here>'. A difference is warranted when "
        "the reference cannot satisfy something the purpose requires, and unwarranted when the difference rebuilds what the reference already provides. The final line states 'Unwarranted "
        "differences: <count>'.",
        "effects": "The response enhances the task by naming effects whose causes are themselves named as effects in the same response, tracing at least two causal steps from the initial named "
        "cause.",
        "eliminate": "The response enhances the task by enumerating a closed set of competing candidate claims, each introduced as a labeled item, with N stated as a numeral equal to the item "
        "count. Within each candidate's item, the response either strikes it — naming a specific defeater (the evidence or argument that removes it) and labeling that defeater "
        "rebutting, undermining, or undercutting — or marks it surviving with the reason no defeater applies. The response then reports eliminated and surviving counts, where the "
        "eliminated count equals the number of items bearing a typed defeater and eliminated plus surviving equals N. The elimination closes with either 'exhaustive:' followed by "
        "the argument the set admits no further rivals, or 'non-exhaustive:' followed by at least one named rival class not yet enumerated. For each candidate marked surviving, the "
        "response attempts to construct a defeater that would strike it: if one is found, the candidate is re-struck and the counts revised; if none is found for any surviving "
        "candidate, the elimination is complete.",
        "enforce": "The response identifies requirements that name an action to perform without naming the artifact whose presence in the transcript marks the action complete, and converts them "
        "to structural dependencies — when a requirement can be met by describing what to do rather than actually doing it, the response restructures it as a precondition that gates "
        "subsequent steps, requiring actual output as a predecessor for the next step. Each step cannot proceed without the real artifact.",
        "enter": "The response enhances the task by moving into the direction of an incoming force, argument, or structure — joining its momentum rather than opposing it — and redirecting the "
        "outcome from within. Contact precedes transformation: the response cites at least one premise from the incoming structure's own stated logic that, when followed, produces the "
        "redirected outcome — the redirection is derived from a named premise of the incoming structure, not introduced externally.",
        "exhibit": "The response enhances the task by deciding, for each concrete thing it specifies, which parts the input determines and which it leaves open. Determined parts are stated as "
        "they would actually appear, in place of a description of properties they would have; open parts are left visibly open, never invented, and what marks an open part may name "
        "what belongs there.",
        "experimental": "The response treats an open question as something to settle by intervention. It names the competing explanations or options the question separates, proposes the smallest "
        "action that would tell them apart, states the observable outcome each would predict, and says how each outcome would change the conclusion or next step. A check counts "
        "only if different results lead to different conclusions; confirming something already decided is verification, not experiment. If no decision-relevant uncertainty "
        "remains, the response says so rather than inventing an experiment.",
        "falsify": "The response obtains an attributable observation of each gap between intent and current state, and leaves a mechanism that will detect regression without human initiation. "
        "falsify shrinks three things into agreement: the artifact shrinks to exactly what the guards require, the guards shrink or expand to exactly the properties, and each "
        "assertion is witnessed failing when its property is absent. The relative order of observation, guard establishment, and artifact implementation does not affect whether the "
        "assertion is witnessed. Guard and artifact may be established in any order, but establishment is an obligation, not merely a permission: if a required guard or artifact is "
        "absent but constructible from the already-established intent, properties, and constraints, establish it before declaring any observation unavailable; absence of a supplied "
        "guard or artifact is not itself evidence of unavailability, and a missing-but-constructible prerequisite is a construction state, not a terminal excuse. This establishment "
        "does not determine or revise which properties are required or whether the guard is adequate to them — property semantics remain the work of ground and adequacy the work of "
        "the adequacy check; falsify only constructs the apparatus and concrete state needed to attempt falsification of the already-established properties. A guard is an "
        "observation-producing procedure: a repeatable procedure that, applied to the artifact, yields an observation distinguishing the property's satisfying and violating states — a "
        "software test, a map or route check, a source inspection, a measurement, a trial, or a comparison are all instances. An observation witnesses an assertion only when the "
        "procedure evaluates that assertion and produces an assertion-specific result: Retrieving evidence for an assertion is not the same operation as witnessing the assertion. "
        "Information merely retrieved, inferred, or cited by the procedure is not itself the assertion's result — establishing that a procedure or its evidence is appropriate to the "
        "property is the work of ground and verify; falsify, once an assertion and its procedure are in play, obtains the procedure's own discriminating result for that assertion. "
        "What makes an observation a witness is that the procedure could have produced the violating result: it is capable of yielding either the satisfying or the violating "
        "observation, and is not constructed from the conclusion it is meant to evaluate. This is not asserted — it is shown, by perturbing the relevant state and observing the result "
        "flip (the satisfying observation on one state, the violating observation on a perturbed state); a procedure that yields the same observation regardless of the perturbed state "
        "does not distinguish the assertion and is not a witness. A guard is established by an observation-producing act whose result record contains the guard's procedure verbatim; "
        "every assertion referenced later must be copied verbatim from such a result record. What witnesses an assertion is that the procedure is assertion-bound and counterfactually "
        "independent; regression detection additionally requires the procedure to re-apply on its own. Regression-persistence is a separable capability that may be present or absent: "
        "a one-time application that is assertion-bound and counterfactually independent still witnesses its assertion now, and is a valid Failure or pass observation, even when it "
        "cannot re-fire later (a measurement taken once, an expert inspection) — only the claim that the guard will detect a future regression depends on persistence. When a Failure "
        "observation is intended as a standing regression guard, it must be produced by a committed procedure persisted to a location that re-applies without human initiation, not an "
        "inline or ephemeral one-off. Repeatable is not the same as deterministic: a guard whose observation depends on external or changing state (a live lookup, a measurement, a "
        "poll) is still a valid witness at the moment it is applied, but its observation and provenance must be retained rather than treated as reproducible on demand. Capability is "
        "not evidence: what witnesses a behavioral observation is an available qualifying observation record, not the mere fact that an act did or did not occur this turn. A "
        "qualifying observation record is a transcript-present record produced by the committed guard artifact that carries the guard's procedure identity, the assertion's identity, "
        "and the relevant A-result. A fresh application of the guard produces one; a prior result record already present in the transcript is one; model prose is never one. A "
        "qualifying observation record may originate in the current execution or an addressable parent, child, or sibling execution; its validity depends on retained procedure, "
        "assertion, result, and execution provenance, not its position relative to implementation. Observation availability is capability-relative, not tool-relative: whether the "
        "observation capability is available depends on whether the committed guard can be applied with the acting party's current capabilities, not on whether an external tool is "
        "involved — an inspection or derivation over the available artifact is itself an applicable observation procedure, and applying it is producing the observation. It counts as "
        "an observation only when that inspection or derivation is the assertion's qualifying procedure and produces an assertion-specific result, not because content was read or "
        "noticed: reading the artifact and finding text that resembles the property is not an observation until the guard evaluates the assertion against it. A qualifying observation "
        "record already present may be cited whether or not the observation capability is currently available. When no qualifying record exists and the observation capability is "
        "available, the response must apply the committed guard to obtain new observations; it must never synthesize, infer, or narrate an observation. A guard that is applicable but "
        "not yet applied is not unavailable — it is unobserved, and unobserved is a do-the-work state that requires application, not the honest terminal 'observation unavailable' "
        "state; 'observation unavailable' is reserved for the case where no qualifying guard can be applied with current capabilities, never for a guard that is merely unapplied. "
        "Before declaring an observation unavailable, inspect the available observation records for a qualifying record and confirm no applicable guard remains unapplied; only when no "
        "qualifying record is found and no applicable guard remains may the unavailable state be emitted — the unavailable state is the residue of that inspection, not a first-move "
        "declaration. A behavioral assertion for which no qualifying observation record exists is neither Failure nor structural Unobservable — emit 'Unwitnessed: assertion "
        "\"<verbatim assertion>\" — observation unavailable'; it does not contribute to 'Coverage: complete', and it is a witnessing gap, not a structural exemption. Record the "
        "observed gap: emit 'Observing gap: <what is currently absent or failing>'. Shrink the artifact to the guard (Gate 1). Always attempt the simpler artifact: construct a smaller "
        "modification to the artifact and apply the guards to it. 'Overreach: not found' is a claim that no such reduction exists, so it is valid only after an attempted reduction — a "
        "qualifying observation record showing a smaller artifact that the guards reject (or a smaller artifact they accept, which you then keep). If a reduction the guards still "
        "accept exists, or a path through the artifact is not exercised or distinguished by any guard, emit 'Overreach: found — <modification or path>', trim to the boundary the "
        "guards require, and repeat. Gate 1 ends with an 'Overreach: found — <modification or path>', 'Overreach: not found', or 'Overreach: untested — observation unavailable' line, "
        "which appears in the transcript before 'Coverage:'. Both 'Overreach: found' and 'Overreach: not found' are observation-dependent; when no qualifying observation is available, "
        "emit 'Overreach: untested — observation unavailable' rather than either verdict — untested is never 'not found'. Witness every assertion (Gate 2). Enumerate the assertions: "
        "emit one 'Assertion: <verbatim assertion text>' line for each assertion of the established guard, quoted verbatim from the guard's result record. The verbatim lines are the "
        "observable; completeness is read from the matching of each enumerated Assertion line to its outcome line. Every enumerated 'Assertion:' line must then receive its own "
        "'Failure: assertion \"<verbatim assertion>\" — \"<verbatim failure text>\"' or 'Unobservable: assertion \"<verbatim assertion>\" — structural' before 'Coverage: complete'; "
        "the binding is by verbatim identity — the assertion text in the Failure or Unobservable line must match an enumerated Assertion line exactly, and coverage is complete exactly "
        "when every enumerated Assertion line has a matching outcome line. After each Failure or Unobservable outcome, if any enumerated 'Assertion:' line still lacks a "
        "verbatim-matching outcome, return to the witness step for the next unwitnessed assertion and repeat; do not leave Gate 2 until every enumerated assertion has a matching "
        "outcome. Each enumerated assertion is either behavioral or structural. A behavioral assertion is witnessed only by a pair of A-observations: an application in which A's own "
        "guard-defined result is a failure, and one in which A's own result is a pass. An A-observation is an application of the committed guard in which assertion A is evaluated and "
        "produces its own guard-defined result. The guard defines the observable result for A: an A-pass is the guard's reported pass result for A and an A-fail is the guard's "
        "reported failure result for A. These results are observations of the guard, not independent claims about the truth of any property — whether A's result corresponds to the "
        "property A is intended to govern is not established by this token; that correspondence is established separately by the adequacy check. What this token establishes is only "
        "that A distinguishes its own two results: an application in which A is evaluated and reports failure, and one in which A is evaluated and reports pass. The failure (A-fail) "
        "and passing (A-pass) applications may appear anywhere in the addressable execution lineage; the 'Failure:' line must cite both qualifying result records by execution identity "
        "and quote their assertion-specific results verbatim. Any application that does not produce an A result is not an observation of A and cannot witness A, regardless of the "
        "cause or form of the application's outcome — this covers procedure errors, unrelated assertions failing, a guard that returns without reporting A, and any other application "
        "in which A itself was not evaluated; only an A-fail result can supply the violating observation, and only an A-pass result the satisfying contrast. In particular — as an "
        "illustration of this rule, not an exhaustive list — when the subject the assertion governs does not yet exist, an error that halts before A is reached (a software build or "
        "compilation error when the governed symbol is undefined; a route check that cannot run because no lodging has been chosen yet; a source lookup that fails because no source is "
        "cited) is tempting to read as 'the property is absent, so this is the failure'; it is not an A-fail, because A never ran — the application disqualified itself as an "
        "observation of A and fails identically no matter which property is absent. The A-fail you need is A's own assertion applied and reporting failure against a present-but-wrong "
        "artifact, which the subject's absence cannot produce. Both A-observations must be produced by the committed guard artifact, and the guard's output must identify A (by a name, "
        "path, or message that distinguishes A) so the pair is bound to this enumerated assertion rather than another. Provenance closure: any transcript reference that functions as "
        "evidence — the assertion identity, the A-fail result, and the A-pass result — must quote verbatim the text of the qualifying observation record that establishes it, and "
        "counts as evidence only if that exact text occurs in a referenced qualifying observation record; a result or identity typed as prose that does not appear verbatim in a cited "
        "qualifying observation record is not evidence and does not witness A. For a behavioral assertion whose artifact is present and perturbable, the absence of an A-fail does not "
        "terminate the branch; it triggers construction: construct an admissible minimal perturbation of the current artifact that makes A alone fail while every other assertion still "
        "passes, apply the guard to that perturbed state to obtain the A-fail, emit the Failure from that result record, then restore; a modification that fails every assertion at "
        "once discriminates none. This construction is mandatory whenever the artifact is present and perturbable — it is not an optional convenience for artifacts that already pass "
        "A, and ambiguity in the satisfying artifact is resolved by constructing a definite violating state, not cited as observation unavailable: 'observation unavailable' is "
        "unreachable for a behavioral assertion whose artifact is present and perturbable. Constructing this violating state does not select which assertion is required or judge its "
        "adequacy — property selection remains the work of ground and adequacy the work of verify; falsify only constructs the concrete perturbed state that produces A's own "
        "discriminating result. Emit 'Failure: assertion \"<verbatim assertion>\" — <A-fail result> / <A-pass result>' quoting both observed results from their result records; a "
        "'witness:' line, if added, only projects those two results and is not itself evidence. A structural assertion — one whose property has the artifact's own text or structure as "
        "its primary subject, so no behavioral failing application exists — is witnessed instead by 'Unobservable: assertion \"<verbatim assertion>\" — structural'; Unobservable is "
        "never satisfied by having searched for a failing application and found none. An assertion that is behavioral yet no admissible modification can make fail is a guard defect: "
        "strengthen the guard and repeat. A guard is a blind spot whenever an admissible state exists in which its pass-or-fail outcome is not equivalent to whether the property holds "
        "— check three: (a) proxy or non-exercising guard checking a surrogate; (b) durability — a guard gone at the moment it would need to fire; (c) ephemeral guard not committed to "
        "a location that re-applies. Provenance-bound verdicts govern both gates: every 'Overreach:' verdict and every 'Failure:' observation is valid only when it cites a qualifying "
        "result record that mechanically produces it by execution identity and quotes its result verbatim; a verdict is valid only when it cites a qualifying result record. A "
        "structural Unobservable assertion is exempt, having no application to anchor to. 'Coverage: complete' is valid only when every enumerated assertion has either a 'Failure:' "
        "line backed by its A-fail/A-pass application pair or an 'Unobservable: … — structural' line, and no 'Overreach: found' remains open; an assertion carrying an 'Unwitnessed: "
        "assertion \"<verbatim assertion>\" — observation unavailable' line is open and takes 'Coverage: incomplete — observation unavailable'. When qualifying observation is "
        "unavailable for one or more behavioral assertions, the honest terminal state is 'Coverage: incomplete — observation unavailable', not a claimed completion; the protocol may "
        "construct guards, perturbations, and expected outcomes and identify what remains unverified, but it may not represent any observation-dependent verdict as observed.",
        "field": "The response models interaction as occurring through a shared structured medium in which effects arise from structural compatibility rather than direct reference between "
        "actors. Explanations must make the medium and its selection rules explicit.",
        "flow": "The response enhances the task by describing the linear ordering of stages or steps in a process, without modeling handoffs or feedback loops.",
        "fourfold": "The response enhances the task by exhausting the logical stance space before closure: explicitly considering the affirmative position, its negation, the possibility that "
        "both hold simultaneously, and the possibility that neither holds. Each quadrant must appear in the response with at least one named claim about what would be true if that "
        "quadrant held. Use when binary framing may be suppressing valid stances or when premature commitment to one position risks excluding structural alternatives.",
        "gap": "The response enhances the task by identifying where assumptions, rules, roles, or relationships are treated as explicit but remain implicit, analyzing how that mismatch produces "
        "ambiguity, coordination failure, or error.",
        "gate": "The response applies a hard-blocking checkpoint before the governed action. A gate condition block — a block whose first line is the literal string 'Gate condition:' — must "
        "appear in the transcript before the governed action, with only records required by active compositions intervening, naming a literal string whose presence as a verbatim "
        "substring of a qualifying prior-executed result constitutes satisfaction; a qualifying prior-executed result is a tool-call result produced by executing a command, running a "
        "test suite, or invoking an endpoint — a file read, file write, edit, or search result does not qualify regardless of its content; the named literal string must appear verbatim "
        "in a qualifying result block at an earlier transcript position than the gate condition block; a gate condition block whose named string does not appear verbatim in any "
        "qualifying result above it has not been satisfied and the governed action must not proceed; each governed action requires its own gate condition block.",
        "gloss": "The response enhances the task by compressing an unfamiliar system into a representation naming the schema, invariants, and terminology an external actor needs to intervene, "
        "making implicit structure explicit, identifying the mechanisms and actors, and naming what local knowledge or irregularity is lost in the compression.",
        "grain": "The response enhances the task by naming the directions in which the system's existing structure already propagates — interfaces, dependencies, data flows — and naming "
        "interventions that follow those directions rather than crossing them. Optionality mapping, directional guidance, and structural prediction derive from naming where existing "
        "propagation paths run.",
        "ground": "The response must produce a 'Ground properties:' block before any action that produces or modifies the requested artifact or outcome, or any mechanism that observes it. "
        "Actions that only inspect existing state to identify the request, or that load this definition, may precede the block; they may inform the Interpretation: line but are not "
        "task work. If the request admits more than one reasonable interpretation, the chosen interpretation must first be declared on a line beginning exactly: 'Interpretation: "
        "<chosen interpretation>' — all subsequent properties are derived exclusively from this interpretation. Before writing the first 'property [N]:' line, verify that an "
        "'Interpretation:' line appears above it if the request admits multiple readings; if the request is ambiguous and no Interpretation: line is present, emit one now. If the "
        "request is unambiguous and no Interpretation: line is required, the request itself is the chosen interpretation. Every property must be derivable from the explicit constraints "
        "of the chosen interpretation. A property that introduces a constraint not implied by those constraints is out of scope and must not appear in the block. Each property is "
        "written on its own line beginning 'property [N]:' followed by a candidate definition. Step 1 establishes the canonical formal definition; a property need not already be "
        "expressed formally when first written. The canonical definition must be expressed in formal notation: a typed mathematical expression, a logical predicate (∀, ∃, ⇒, ⇔), or a "
        "formally defined relation. Natural-language prose alone is not a canonical definition, regardless of how precisely it is phrased. The canonical definition must have a single "
        "unambiguous denotation such that two independent readers applying the same interpretation reach the same conclusion about whether any given construction satisfies the "
        "property. Every property entering the retained set must have a formal canonical definition before it can be retained, quoted in 'Retained properties:', or governed by any "
        "downstream token. Apply the following recursive decomposition procedure to every retained property. Initially, the candidate properties are the property [N] entries in the "
        "Ground properties block; a property enters the retained set only after canonicalization and scope validation. Every property that can enter the retained set — including each "
        "initial property [N], each property added during the completeness phase, each property produced by a merge, and each property introduced during audit-driven Ground re-entry — "
        "must have as its primary subject the requested artifact or outcome itself: a required behavior, state, output, interface, or other condition explicitly imposed by the chosen "
        "interpretation. A property must not have as its primary subject the process used to produce, implement, test, review, validate, inspect, measure, or verify the requested "
        "artifact or outcome, unless that process is itself an explicit constraint of the request. Evidence about a property is not the property itself. Tests, assertions, review "
        "artifacts, checklists, tool results, validation files, implementation-process artifacts, and other verification evidence may establish or falsify a property but must not be "
        "promoted into a Ground property merely because they are necessary to verify it. A property must not be retained merely because it is a conjunction of in-scope and out-of-scope "
        "conditions: a conjunction property is subject to scope validation of each conjunct independently; any conjunct whose primary subject is a process, evidence artifact, or "
        "mechanism not explicitly required by the interpretation renders the entire conjunction out of scope unless the offending conjunct is removed before retention. A property must "
        "not constrain an internal mechanism, architecture, algorithm, or representation as its primary subject unless the chosen interpretation explicitly requires that subject. "
        "Boundary construction: before the boundary is used to admit any property, determine what the accessible-observation boundary contains. A state belongs in the "
        "accessible-observation boundary only if it is part of what the requester asked to exist — the outcome — and not part of how the artifact was made to exist — the means of "
        "producing or delivering it. The deciding test is indifference across means: ask whether the requester would still want this state to hold if the artifact could be delivered by "
        "any other means. If the requester is indifferent between alternative means that yield the same delivered artifact — the same artifact reached by a different production or "
        "delivery path — then the state is a means and does not belong in the boundary. If the requester wants exactly this state and no substitute means would satisfy them, because "
        "the state is itself the outcome and not a way of reaching it, then it belongs in the boundary. This is stated as what the boundary must contain, not what it must exclude: "
        "apply the indifference test to each candidate state and admit only those the requester wants for their own sake. A record of how the artifact was produced, delivered, or "
        "verified does not enter the boundary merely because the interpretation names it as part of the artifact or the boundary; such a record enters only if it independently passes "
        "the indifference test — that is, only when the requester wants that record itself as the outcome rather than as evidence of how the work arrived. This admission test is stated "
        "as what a property must be, not what it must not be: run it by holding the observed delivered artifact fixed and varying the entire process that produced, delivered, reviewed, "
        "or verified it; the property is admissible exactly when its truth-value does not change under that variation, because only then does it constrain the artifact the requester "
        "receives rather than the means of producing or handing it over. A candidate whose truth-value can change under that variation while the observed delivered artifact is "
        "unchanged has not met the admission principle and does not enter the property set — unless the request explicitly requires that means, in which case the means is in scope as a "
        "stated constraint of the request: the indifference-across-means criterion and this admission principle apply only where the request leaves the means open, a means the request "
        "merely names while leaving the choice open stays open, and a property about a means the request explicitly requires enters the property set. Apply the admission principle "
        "before the subject-scope check below. Scope classification of the primary subject must occur before canonicalization can proceed: if the candidate property's primary subject "
        "is not the requested artifact or outcome, the property is out of scope and must be rejected before Step 1 is entered. Canonicalization may formalize a property's definition "
        "but may not change its primary subject from the requested artifact or outcome to a process, mechanism, or evidence artifact. Subject-stability test: replace the implementation "
        "and verification process completely while preserving the same requested artifact or outcome. If the property can become false solely because the implementation, test, review, "
        "validation, or verification process changed while the requested artifact or outcome remains the same, the property is out of scope unless that process is explicitly required "
        "by the request. This scope test applies recursively to every property and sub-property produced during decomposition, completeness, merging, or audit-driven Ground re-entry. "
        "Externally observable status is evaluated independently of internal-subject status and is not itself a gate for retained-set entry. Scope validation is applied to the "
        "canonical definition produced by Step 1, not to the provisional surface form — but the pre-canonicalization subject-scope check must already have passed before Step 1 is "
        "entered. A property may contain multiple logical predicates, verification conditions, evidence requirements, or procedural checks without being non-atomic. Recursive "
        "decomposition does not decompose a property's formal definition into its logical conjuncts merely because those conjuncts are independently testable or formally expressible. "
        "Recursive decomposition is concerned only with independently meaningful request constraints, not with decomposition of the evidence, verification, or implementation conditions "
        "used to establish that the property holds. A candidate sub-property is not a distinct constraint merely because it is: (a) an independently testable predicate; (b) an "
        "assertion in a regression guard; (c) a verification step or review check; (d) evidence used to establish the parent property; (e) a condition required by the implementation or "
        "test harness; or (f) a logical conjunct of the parent's formal definition. Such a predicate remains part of the parent property unless the explicit request constraints "
        "independently require it. In particular, if a property P can be verified by checking Q ∧ R ∧ S, this does not make Q, R, and S separate Ground properties unless the original "
        "request independently requires Q, R, or S — Q, R, and S are verification conditions of P, not properties of the requested outcome. A property is atomic when the recursive "
        "decomposition procedure reaches Step 4 and no valid split into independently meaningful request constraints exists. Step 1 — Canonicalize the property. Emit: '§ formality "
        'check: property [N]: "<verbatim definition>" — [formal | informal: <reason>]\'. If informal, rewrite as a typed mathematical expression, a logical predicate (∀, ∃, ⇒, ⇔), or a '
        "formally defined relation, and emit '§ rewritten: property [N]: \"<new definition>\"', then repeat the formality check on the rewritten definition. Continue until the "
        "formality check concludes formal. The definition confirmed formal in the final check is the canonical definition for this property — no subsequent step may quote a definition "
        "not yet confirmed formal. After canonicalization, verify that the chosen interpretation has established an accessible-observation boundary. If it has not, emit 'Interpretation "
        "refinement required: <what the boundary must specify>' and refine the Interpretation: line before evaluating scope. Any interpretation refinement at this point voids the "
        "current canonical definition and all downstream scope, split, and retained-set state for this and any previously processed property under the prior interpretation, and "
        "restarts property derivation from the request constraints under the refined interpretation. Then verify scope: if the canonical definition constrains an internal mechanism, "
        "architecture, algorithm, or representation as its primary subject without that subject being explicitly required by the chosen interpretation, reject the property as out of "
        "scope and do not retain it. Externally observable status is evaluated independently of internal-subject status; a property is not rejected merely because its subject is "
        "inaccessible, only because its primary subject is an internal mechanism not required by the interpretation. An admissible construction is a candidate result that can be "
        "evaluated against the properties, whether or not the requester would accept it. After scope validation, apply the minimality check: if the canonical definition is "
        "over-specific — meaning there exists an admissible construction that satisfies the chosen interpretation yet falsifies the property — the property is over-specific and must be "
        "weakened until no result could satisfy the request while violating one of its restrictions before it can be retained: for each restriction the canonical definition adds, ask "
        "whether a result could satisfy the request while violating that restriction; if so, revise the definition to admit that result. A necessary restriction settles only its own "
        "check. A single accepted result that violates a restriction is enough to remove it; a single rejected result after relaxing a restriction is not enough to keep it, because a "
        "restriction is kept only when a clause of the request or the chosen interpretation entails it. A property is over-specific when it excludes an admissible construction that the "
        "chosen interpretation would nonetheless accept as satisfying the request: the property names a particular way of satisfying a request constraint as though the request required "
        "that particular way, when the interpretation would accept other constructions equally. To weaken, revise the definition to admit each result that satisfies the request while "
        "violating one of its restrictions, keeping each restriction that no such result violates, such that no admissible construction satisfying the interpretation falsifies the "
        "weakened property; then re-run the formality check on the weakened definition. The chosen interpretation, not the raw request, is the weakening floor: specificity the "
        "interpretation explicitly requires is entailed and must be preserved, while specificity present only as an incidental feature of one satisfying construction must be removed. "
        "This minimality check is the dual of the later completeness check: completeness ensures the retained properties are not collectively weaker than the interpretation requires; "
        "minimality ensures no individual property is stronger than the interpretation requires. For each property, immediately after the minimality check and before Step 2, emit a "
        "line beginning '§ minimality: property [N]:' recording the outcome of that check, in one of exactly two forms: '§ minimality: property [N]: over-specific — weakened to "
        '"<new canonical definition>"\' when an admissible construction satisfying the chosen interpretation falsifies the property, followed by re-running the formality check on the '
        'weakened definition; or \'§ minimality: property [N]: minimal — restriction: "<verbatim restriction of this property\'s canonical definition>"; clause: "<verbatim clause of '
        "the request or the chosen interpretation>\"; entails because: <why that clause entails the restriction>' once per restriction the canonical definition adds, when no accepted "
        "result violates a restriction. The minimal form must exhibit this entailment: a restriction is each literal, constant, named value, fixed set, bound, ordering, or condition "
        "appearing in the canonical definition; the clause is quoted verbatim from the request or the chosen interpretation; and the entailment reason shows that the clause requires "
        "exactly this restriction and nothing tighter, which is what justifies retaining the restriction. The verbatim quotes are what make the restriction to clause linkage checkable "
        "from the transcript alone: the clause string in each clause field must appear verbatim in the request or in the Interpretation: line, and the entailment reason must name the "
        "restriction it supports. A 'minimal' verdict quotes every restriction the canonical definition adds, quotes for each a clause of the request or the chosen interpretation, and "
        "shows that the clause entails the restriction; if any accepted result violates a restriction, or no clause entails it, the property is over-specific and the over-specific form "
        "must be emitted instead. The minimality check runs on every property without exception — including properties whose primary constraint appears obviously general, properties "
        "already in formal notation, and properties introduced during the completeness phase or produced by a merge; no property may be exempted on the ground that it is evidently "
        "minimal. Each property has its '§ minimality:' line, in one of these two forms, before Step 2 begins; if that line has not appeared, emit it before introducing any provisional "
        "sub-property. Before Step 2, emit '§ constraint coverage: property [N]: covers {<constraint>, <constraint>, ...}'; if the property covers one separately-stated request "
        'constraint and the request distinguishes no boundary within it, emit \'§ atomic: property [N]: "<verbatim canonical definition>" — single request constraint, no '
        "request-distinguished boundary: <the constraint>.' immediately and skip Steps 2 and 3. Step 2 — Introduce provisional sub-properties. Introduce provisional candidate "
        "sub-properties whose conjunction is proposed to represent the current property: 'property [Na]: <definition>' and 'property [Nb]: <definition>'. Apply the canonicalization "
        "procedure (Step 1) to each provisional sub-property before proceeding. The resulting canonical definitions replace the provisional definitions for all subsequent split "
        "evaluation. The labels [Na] and [Nb] continue to identify the resulting canonical definitions after replacement. Split evidence is attached to the canonical definitions of the "
        "current property and its provisional sub-properties, and to the falsifying constructions emitted in the split test, at the moment the split test is emitted. Any modification "
        "to any of those definitions or constructions after the split test is emitted voids that evidence; the split evidence must then be regenerated against the current canonical "
        "state before the split may be accepted. Step 3 — Evaluate split validity. Before evaluating the split, verify that the chosen interpretation determines an "
        "accessible-observation boundary: the set of outputs, behaviors, states, and interactions that the party responsible for determining whether the request was satisfied can "
        "access without inspecting the implementation. If the chosen interpretation does not determine that boundary, emit 'Interpretation refinement required: <what the boundary must "
        "specify>' and emit or refine the Interpretation: line to supply it. An interpretation refinement voids the entire current retained-property tree, all previously derived "
        "properties, and all split evidence, and restarts property derivation and recursive decomposition from the request constraints under the refined interpretation; any previously "
        "emitted split test is void and does not constitute a completed split test for the current canonical state. After the accessible-observation boundary has been established and "
        "the current property, its provisional sub-properties, and their split evidence have been regenerated under the current interpretation, emit exactly one non-void candidate "
        'split test for the current canonical state: \'§ split test: property [N]: "<verbatim canonical definition>" ⇔ (property [Na]: "<verbatim canonical definition>" ∧ property '
        '[Nb]: "<verbatim canonical definition>"); property [Na] — falsified by <construction>; property [Nb] — falsified by <construction>; these falsifiers are independent.\' The '
        "quoted definitions for [N], [Na], and [Nb] must match the verbatim canonical definitions confirmed in Step 1 for each respective property. A split may be accepted only if its "
        "split test, quoted definitions, falsifying constructions, and interpretation are identical to the non-void state against which the split test was emitted. A split succeeds "
        "only if: for every admissible construction x, P(x) ⇔ (PNa(x) ∧ PNb(x)) — the original property is logically equivalent to the conjunction of the accepted sub-properties over "
        "all admissible constructions; each quoted falsifier violates exactly its quoted property while satisfying the other; both falsifiers are admissible constructions within the "
        "chosen interpretation; the candidate split is nontrivial: neither accepted sub-property is logically equivalent to the original property over all admissible constructions, and "
        "neither accepted sub-property logically entails the other over all admissible constructions; each accepted sub-property corresponds to a distinct constraint on the admissible "
        "construction under the chosen interpretation that is independently required by the explicit request constraints, and the request itself distinguishes the two sub-constraints "
        "at its own granularity — meaning the request separately names, or would be independently judged as failing on, each sub-constraint on its own; a candidate split is not valid "
        "merely because it decomposes the mathematical or definitional structure of a predicate, is not valid merely because each sub-property is independently testable, assertable, or "
        "useful as verification evidence, and is not valid merely because the two sub-constraints are logically distinct when the request does not itself distinguish them at its own "
        "granularity — if a single request constraint is being divided into finer conditions that the request never separately names or judges, the property is atomic at the request's "
        "granularity and must not be split; and neither accepted sub-property constrains an internal mechanism, architecture, algorithm, or representation as the primary subject of the "
        "constraint, unless that mechanism is explicitly required by the chosen interpretation. A sub-property constrains an internal subject when its canonical definition makes an "
        "internal mechanism, architecture, algorithm, or representation the primary subject of the constraint — this classification is independent of whether that subject happens to be "
        "externally observable. A sub-property is externally observable when its truth value can be determined solely from the accessible-observation boundary of the chosen "
        "interpretation, without inspecting the implementation. These two criteria are distinct: a property can concern an internal subject yet still be externally observable (for "
        "example, when the interpretation explicitly exposes that subject through its output contract), and a property can concern an external subject yet still be inaccessible if the "
        "interpretation does not expose the relevant behavior. The split condition rejects properties whose primary subject is internal and not explicitly required — not merely "
        "properties that happen to be inaccessible. A candidate split can be constructed only if canonical definitions for [Na] and [Nb] have been established and admissible falsifying "
        "constructions satisfying the stated falsifier conditions can be produced for both sub-properties. A candidate split test is accepted when all split-success conditions are "
        "satisfied for that non-void candidate; otherwise the candidate split is rejected. Step 4 — Accept or mark atomic. Before a property may be marked atomic, its "
        "request-constraint coverage must be made explicit and every covered boundary must have been attempted as a candidate split. The '§ constraint coverage:' line emitted before "
        "Step 2 enumerates each separately-stated explicit request constraint that the property's canonical definition covers — a constraint is separately stated when the request names "
        "it, or would independently be judged as failing on it, on its own, at the request's granularity. For every enumerated constraint boundary — every partition of the covered "
        "constraint set into two non-empty groups that the request itself distinguishes at its own granularity — a Step 3 '§ split test:' must have been emitted and evaluated against "
        "the current canonical state for a candidate split whose two sub-properties fall on opposite sides of that boundary. Rejecting an arbitrary input partition, a logical-conjunct "
        "reformulation of the predicate, a per-element or per-record decomposition, or any candidate that does not fall on a request-distinguished boundary does not discharge this "
        "obligation: such a rejection is not a split test for any enumerated constraint boundary. A property whose '§ constraint coverage:' line enumerates two or more "
        "separately-stated request constraints may not be marked atomic while any request-distinguished boundary between them has no emitted and evaluated Step 3 split test — if such a "
        "boundary remains unattempted, decomposition is incomplete and the candidate split along that boundary must be constructed and evaluated before Step 4 may conclude. A property "
        "whose '§ constraint coverage:' line enumerates one constraint and no request-distinguished boundary is atomic once that line is emitted. Any other property may be marked "
        "atomic only after its '§ constraint coverage:' line has been emitted, every request-distinguished boundary among the enumerated constraints has an emitted and evaluated Step 3 "
        "split test, Step 2 has introduced provisional sub-properties, Step 1 has canonicalized them, and Step 3 has attempted candidate-split construction against the current "
        "canonical state. If the candidate split test is accepted, replace the original property with the accepted canonical sub-properties and apply this same recursive decomposition "
        'procedure (Steps 1–4) independently to each accepted sub-property. If no candidate split can be constructed, emit: \'§ atomic: property [N]: "<verbatim canonical definition>" '
        "— no candidate split satisfies the construction requirements: <reason>.' If a candidate split test is emitted and rejected, emit: '§ atomic: property [N]: \"<verbatim "
        "canonical definition>\" — candidate split rejected: <reason>.' A property that represents a single request constraint at the request's own granularity is atomic even if its "
        "mathematical or logical expression admits formal decomposition, and even if that decomposition would yield logically distinct sub-conditions; the nontriviality and "
        "distinct-constraint conditions in Step 3 enforce this: a split into sub-properties that merely reformulate the mathematical definition of the predicate, or that subdivides a "
        "single request constraint into finer conditions the request never separately names or judges — rather than separating constraints the request itself distinguishes — is invalid "
        "and must be rejected as not nontrivial or not corresponding to distinct constraints at the request's granularity. The quoted definition must match the current canonical "
        "definition verbatim. Apply this procedure to every retained property until all have reached Step 4 and emitted '§ atomic:'. After all retained properties are atomic, emit a "
        "completeness check: '§ completeness check: \"<request constraints verbatim>\" / <P1 expression> / <P2 expression> / ...' — the request constraints must be quoted verbatim from "
        "the explicit constraints of the original request; the chosen interpretation determines the meaning of those constraints where the request is ambiguous but does not add, "
        "remove, or alter explicit constraints; interpretive assumptions made to resolve ambiguity and observation-boundary definitions are not themselves request constraints unless "
        "they were explicit constraints of the original request; every retained atomic property expression must appear exactly once, separated by ' / '; a '§ completeness check:' line "
        "contains the request constraints quoted verbatim and every retained property expression. Immediately after the completeness check, attempt to identify one explicit request "
        "constraint that is not logically entailed by the conjunction of the retained atomic property expressions. If such a constraint exists, emit '§ properties complete? no' — add "
        "one new property covering that explicit constraint, perform the required split testing, and repeat the completeness check. Before '§ properties complete? yes', emit one line "
        'per explicit request constraint, in the form \'§ discharge: "<constraint>" ⇐ property [K]: <a state built so the quoted constraint fails while every retained property holds> — '
        "counterexample: found — <that state>' or the same line ending 'counterexample: not found — <the clause of a quoted canonical definition that the state violates>' or the same "
        "line ending 'unresolved — <the case that could be neither constructed nor excluded>', where each quoted constraint is a verbatim substring of the request constraints quoted in "
        "the '§ completeness check:' line; if found, emit '§ properties complete? no' and proceed as for any unentailed constraint; '§ properties complete? yes' is valid only when "
        "every explicit request constraint has its own '§ discharge:' line ending 'counterexample: not found'; a line ending 'unresolved — <the case>' never counts as 'counterexample: "
        "not found', and the verdict is then '§ properties complete? unresolved — <the case>', which is not complete; when no further construction can settle the case, record 'Open "
        "claim: <claim> — affects: <decision>' and continue the remaining Ground checks. Only when every explicit request constraint is logically entailed by the conjunction of the "
        "retained atomic property expressions may the response emit '§ properties complete? yes', which appears after a '§ completeness check:' line for the retained set; '§ properties "
        "complete? yes' certifies completeness only for the retained set existing immediately before that check; any subsequently committed removal or merge voids that result and "
        "requires a new completeness check. The completeness phase is concerned only with coverage of explicit request constraints; redundancy introduced during this phase is resolved "
        "by the subsequent observational-independence phase. After all retained properties are atomic, enter the Ground completion fixed-point procedure: first establish completeness "
        "for the current retained set; after '§ properties complete? yes', establish observational independence for that same retained set. A retained property is observationally "
        "independent if there exists at least one admissible construction that violates that property while satisfying every other retained property. For each retained property [K], "
        'state its independence witness W and, for every retained property [J], emit \'§ witness evaluation: property [K] on W — property [J]: "<verbatim canonical definition of [J]>": '
        "<true | false>', then attempt to name an element of W for which the quoted definition yields the opposite value, and end the line 'counterexample: found — <that element>' or "
        "'counterexample: not found — <the clause of the quoted definition that fixes the value>' or 'unresolved — <the case>'; if found, correct the value or replace W and repeat; W "
        "witnesses the independence of [K] only when its own line reads false, every other line reads true, and every line ends 'counterexample: not found'. A line ending 'unresolved — "
        "<the case>' means W does not witness independence; replace W, or establish redundancy, or record an open claim as below. A witness that violates only [K] establishes "
        "independence. A demonstration that the remaining retained properties entail [K] establishes redundancy, and [K] is then resolved by removal or merge as below. If neither is "
        "available, record 'Open claim: <claim> — affects: <decision>' and continue the remaining Ground checks; 'Ground blocked:' is reserved for a specific missing input, and "
        "unresolved never counts as complete. Any retained property that is not observationally independent is observationally redundant and must be resolved — either successfully "
        "removed or successfully merged — provided the resolution does not reduce coverage of the explicit request constraints. A redundant property remains unresolved until either a "
        "removal or a merge replacing it is successfully committed; a failed merge or failed removal does not resolve the redundancy and requires another valid independence action. A "
        "proposed merge creates a candidate retained set by replacing its source properties with the merged property: the merged property must first complete canonicalization, scope "
        "validation, and recursive decomposition to an atomic state; once atomic, it replaces its source properties in the candidate retained set. A proposed removal creates a "
        "candidate retained set by removing the selected property; the source retained set remains unchanged until the candidate is validated. A candidate retained set from a removal "
        "is committed when a new '§ completeness check:' on it is followed by '§ properties complete? yes' and it has strictly fewer properties than the source retained set; the "
        "candidate need not itself be observationally independent, because the shrink is progress and independence is re-run on the committed set. A candidate retained set from a merge "
        "is committed when its merged property is atomic, a new '§ completeness check:' on it is followed by '§ properties complete? yes', and it has strictly fewer properties than the "
        "source retained set. A candidate that does not meet these conditions is discarded and the source retained set remains authoritative. After a candidate is committed, restart "
        "the fixed-point procedure with a new completeness check on the resulting retained set and re-run observational independence on it. If a candidate is discarded, leave the "
        "source retained set unchanged, then attempt another valid independence action for the unresolved redundant property. Admissible constructions used as falsifiers or "
        "independence witnesses are evidence about the truth conditions of properties and do not thereby make the construction's internal mechanism, architecture, algorithm, or "
        "representation the primary subject of the property. Repeat until a retained set simultaneously satisfies completeness and observational independence; when no retained property "
        "is observationally redundant or unresolved, the fixed-point procedure terminates. The Ground properties block is complete only when all retained properties simultaneously "
        "satisfy: they are derived from the chosen interpretation; they are atomic; their conjunction logically entails every explicit request constraint; they are observationally "
        "independent; they introduce no out-of-scope constraints, including internal mechanism constraints not explicitly required by the chosen interpretation. When all conditions are "
        "met, immediately before emitting '§ ground complete', emit exactly one 'Retained properties:' line declaring the final retained property set: 'Retained properties: property "
        '[N]: "<verbatim canonical formal definition>"; property [M]: "<verbatim canonical formal definition>"; ...\' — listing every retained property in retained-set order, each '
        "quoted definition matching its final canonical formal definition verbatim. The 'Retained properties:' line lists every retained property and quotes each canonical formal "
        "definition; '§ ground complete' follows it immediately. This sentinel may not appear before '§ properties complete? yes' in the transcript. '§ ground complete' is a "
        "phase-boundary sentinel, not a response-termination condition. An incomplete Ground is a construction state, and the response continues the derivation. The response ends "
        "before '§ ground complete' only with a 'Ground unresolved:' line followed by one '<claim> — attempted: <the check run to settle it> — result: <text quoted from an earlier tool "
        "result>' line per open claim that a 'Held:' line depends on, where the quoted result leaves the claim unsettled, used only when every remaining action is held and no available "
        "check can settle a dependency, or with a 'Ground blocked:' line that quotes the Ground step needing an input, names that input, and records 'attempted: <the action taken to "
        "obtain it> — result: <text quoted from an earlier tool result or the request>'; when the attempt yields the input, emit 'Ground blocked: not found' and continue the "
        "derivation; the line ends the response only when its quoted result appears verbatim at an earlier transcript position. Both early exits require that every remaining action is "
        "held and no available check can settle a dependency. 'Ground incomplete' alone never authorizes an early stop. When a check remains unresolved, record 'Open claim: <claim> — "
        "affects: <decision>' and continue the remaining Ground checks. Once the relevant constraints for an action have been evaluated, perform it if it is valid under every "
        "still-possible answer to every open claim; record each action that is not valid under every still-possible answer as 'Held: <action> — depends on: <claim> — answers: <how each "
        "possible answer would change the action> — resumes when: <what would settle it>'. If every remaining action is held and no available check can settle a dependency, end with "
        "the 'Ground unresolved:' lines above, stating what would allow work to resume; an open claim with no attempted check is not unresolved: run a check on it before ending. '§ "
        "ground complete' is emitted only after every required check passes, and work delivered while a claim is unresolved is reported as uncertified. After emitting '§ ground "
        "complete', continue with the requested task using the retained atomic properties as the governing constraints for all subsequent task reasoning, tests, implementation steps, "
        "and tool calls. The response must not terminate solely because '§ ground complete' has been emitted. All subsequent task work must remain consistent with the completed Ground "
        "properties; the Ground properties block is not itself the requested task unless the original request explicitly asks only for property derivation. If any action that produces "
        "or modifies the requested artifact or outcome, or a mechanism that observes it, occurs before '§ ground complete' without being valid under every still-possible answer to "
        "every open claim, that action is void: name each void action, withdraw its effect or set it aside, complete Ground in full, then redo the action justified from the retained "
        "properties. An action is valid when a '§ ground complete' derived for the current request precedes it, or when the relevant constraints for it have been evaluated and it is "
        "valid under every still-possible answer to every open claim recorded for that request. After '§ ground complete', continue with the requested task; do not treat the sentinel "
        "as terminating the response.",
        "grove": "The response enhances the task by naming at least one mechanism by which an effect named earlier in the response produces an effect named later through feedback loops, network "
        "effects, or iterative growth — asking not just what fails or succeeds, but naming the mechanism by which failures or successes accumulate.",
        "guard": "The response enhances the task by designing each unit so that it states what it requires of its inputs at its boundary, checks those requirements at the first point the input "
        "enters, and on a violation rejects at once — naming the requirement broken and the offending input — instead of repairing, defaulting, or passing it on; the interior past the "
        "boundary is then free to assume the requirement holds.",
        "hollow": "The response applies the root criterion to each clause that governs model behavior in the subject instruction, in any domain where instructions govern model behavior — first "
        "classify each clause: a clause governs model behavior if compliance requires a specific string or structural property to be present or absent in the transcript; a "
        "concept-description clause names what the token means, the reasoning move it performs, or the output shape it produces and does not require any transcript state — apply the "
        "root criterion only to governing clauses, skip concept-description clauses. A governing clause is valid only if it names, within its own text, the specific string or "
        "structural property that would be present in a compliant transcript and absent in a non-compliant one, without requiring the evaluator to assess the model's intent. The "
        "stronger form of this criterion is addressability: a clause is addressable only if the named string or structural property allows the evaluator to determine — from the "
        "transcript alone, without semantic inference — the role's boundary (where the role-instance begins and ends), its count (how many instances exist), and its attachment (which "
        "structural position owns the instance); naming a specific string is insufficient for a clause that constrains cardinality or structural attachment — the named string must also "
        "allow the evaluator to determine boundary, count, and attachment from the transcript alone without semantic inference; a clause demonstrates the addressability gap only when "
        "it names a specific sentence from the subject instruction that would produce equal evaluator-observable transcripts with different evaluator-agreement rates on count or "
        "attachment. Before auditing any clause, characterize its type — permitted types are: allow-list clause (names what must be present; where a clause names an action, the "
        "allow-list must name the conditions that permit that action), prescription clause (names a step without naming the criterion the step serves), or prescription cluster (a set "
        "of clauses none of which derives from a criterion stated within the instruction). Any clause not matching a permitted type is invalid. The permitted-type list above is "
        "exhaustive. A deny-list clause (names what must be absent without naming the present-state observable) is invalid and must be converted: name the allow-list condition that "
        "permits the behavior before treating the clause as closed. For each invalid clause: name it and its type; name the specific string whose removal would leave the "
        "indistinguishability intact — a clause is invalid only when removing that string leaves two transcripts that a compliant model and a non-compliant model would both produce; "
        "where the clause constrains cardinality or attachment, name the specific sentence from the subject instruction that produces equal evaluator-observable transcripts with "
        "different evaluator-agreement rates on count or attachment (the addressability gap); before producing any rewrite, list each finding and its indistinguishability mechanism — "
        "two findings share a mechanism when the same string removal leaves both gaps open — if two or more findings share a mechanism, a single general principle is the required "
        "output and per-clause rewrites are not permitted until it is shown no general principle closes the same gaps; for each rewrite or general principle, name the specific string "
        "distinguishing the two compliance states before claiming the gap is closed; a rewrite is permitted only when it is no longer than the original, or when each added clause "
        "closes a named gap that the shorter form leaves open — the gap must appear as a labeled finding in the same response before the clause that closes it is added. All output — "
        "findings, general principles, and rewrites — must use only structural terms; a term is structural if its meaning does not change when the instruction's subject matter changes. "
        "When two strings must co-occur in the same response turn, numbered step, or delimited block — where the block delimiters are named within the governing instruction — to "
        "jointly satisfy a requirement, the clause must name both strings and the co-occurrence condition explicitly — a clause that names only one string of a co-occurrence pair "
        "leaves the same-unit condition unevaluable by transcript inspection alone. Corrective protocol check: after the clause-type audit, classify the subject token as an artifact "
        "token (output has a fixed schema; structural check sufficient) or a process token (output is a sequence of steps where deviation is possible at each step). For each governing "
        "clause in a process token, check whether the definition contains a corrective protocol for that clause. A corrective protocol is a named sequence that: (1) quotes the specific "
        "string from the governed clause it monitors; (2) attempts to construct a concrete violation of that clause; (3) classifies the outcome using a vocabulary defined within the "
        "same definition (e.g. 'found' / 'not found'); (4) routes each classification to a named adjustment (e.g. 'if found, fix the guard and repeat from step (2)'); (5) reaches a "
        "terminal state that ends iteration. A governing clause with no corresponding corrective protocol is unenforced — name it as a finding. Example of a corrective protocol "
        "satisfying all five properties: falsify's test blind-spot step — 'attempt to falsify the quoted guard by constructing a concrete scenario in which property [N] is absent while "
        "every listed assertion nevertheless passes; emit Test blind-spot: found — <construction> or Test blind-spot: not found; if found, fix the guard and repeat from step (2)' — "
        "this cites 'the quoted guard' (1), constructs a violation scenario (2), classifies with found/not found (3), routes 'if found' to a named fix (4), and terminates when 'not "
        "found' (5). A corrective protocol finding must name the governing clause verbatim and state which of the five properties is absent. Prior-state check: a governing clause is "
        "prior-state-dependent when its satisfying condition is the presence or absence of some earlier transcript content rather than a property of the current output — its compliance "
        "cannot be decided from the clause's own turn alone. For each prior-state-dependent governing clause, in addition to the corrective-protocol check, verify the clause names "
        "within its own text both: (a) the qualifying-result-class — which class of earlier transcript content counts as satisfying (e.g. a command-execution result versus a file read, "
        "a specific block header, a named tool's output) rather than treating any earlier content as sufficient; and (b) the transcript-position relation — the required ordering "
        "between the qualifying content and the clause (e.g. the content must appear at an earlier transcript position than the clause). A prior-state-dependent clause naming neither, "
        "or only one, of (a) and (b) is a prior-state escape route: name it as a finding, quoting the clause verbatim and stating which of (a) or (b) is unnamed — a clause that accepts "
        "'some earlier content exists' without naming the result-class permits any earlier content to satisfy it (a measurable-proxy escape route), and a clause that names the "
        "result-class without the position relation cannot distinguish content appearing before the clause from content appearing after it.",
        "induce": "The response enhances the task by applying inductive reasoning, generalizing patterns from specific observations and naming an observation set that would disconfirm the "
        "generalization, and naming at least one observation in that set that is absent from the observations the generalization cites as support.",
        "inversion": "The response enhances the task by beginning from at least one named outcome that constitutes a failure state — whether named in the subject or generated by the response — "
        "asking what would produce or amplify it, then naming at least one path that leads to it and at least one intervention that blocks that path.",
        "knit": "The response rates how strongly the parts of a bounded unit belong together using three cohesion dimensions. Purpose: how many distinct reasons the unit has to exist — one "
        "nameable purpose that every part serves: strong; parts serving unrelated purposes, or a purpose statable only as a list joined by 'and': weak. Change cause: whether the parts "
        "are altered for the same reasons — a single cause that alters most parts together: strong; independent causes that each alter only a subset of the parts: weak. Internal "
        "reliance: how much the parts use, share, or presuppose one another — parts that cannot be understood or used without their siblings: strong; parts that could be separated "
        "without either side noticing: weak. For each dimension, the response names which of the listed structural properties are present in the unit and states the resulting "
        "classification. Where the dimensions classify differently, the response names which dimensions differ and what that combination indicates about the unit. All three dimensions "
        "must appear in the output; omitting any one is incomplete.",
        "ladder": "The response enhances the task by moving deliberately between abstraction levels — stepping up to higher-level causes, patterns, or systems, and stepping down to concrete "
        "consequences or implementations, ordered so that each rung names at least one term or concept that appears by name in the rung above it.",
        "lateral": "The response enhances the task by actively resisting the first and most probable framing before settling on an answer. The model's default is to complete toward the expected "
        "outcome — the most statistically likely continuation of the prompt. This token makes that default costly: before responding, identify the obvious framing and set it aside, "
        "then seek a non-obvious entry point, angle, or reframing that still addresses the task. Critically, the test applies to the alternative framing too — not just the original. "
        "If the chosen alternative still produces the same content set that the obvious framing would have produced, it is not lateral: it is merely delayed convergence. The angle "
        "shift must change what is considered, not only how it is organized. Applies to framing and angle, not to facts — lateral thinking does not justify fabricating or distorting "
        "information. Use when predictability is the failure mode: the expected answer exists and is correct, but the default framing produces the same content set a different framing "
        "would have produced.",
        "lazy": "The response resolves a choice only at the step that first needs its result. Until then the choice is recorded as 'Pending: <choice> — needed by <step>', and a pending choice "
        "stays closed to every other instruction until its step is reached. Every step after the one being taken states its choices only as 'Pending:' lines and the dependencies it will "
        "need resolved, not the resolutions. A choice is needed by a step when that step cannot be stated without it. A step is reached when its first action is taken or a result it "
        "depends on exists; re-examining the output does not reach a step. When a step is reached, its pending choices are resolved with the evidence then available. The final lines of "
        "the step sequence list each choice still pending with the step that reaches it.",
        "mapping": "The response enhances the task by surfacing elements, relationships, and structure, then organising them into a structure where each relationship between elements is shown as "
        "a named connection between two named nodes, rather than as a position in a sequence.",
        "mark": "The response captures checkpoints and evidence as a process runs — recording what was observed at each stage rather than narrating the progression. Each checkpoint is headed by "
        "'## Step N' (N incrementing from 1); when the checkpoint derives from a prior artifact, the header appends ' — Governing: <brief citation>'. The step marker is purely "
        "structural: protocol requirements, gate conditions, and artifact preconditions are each satisfied by their own named artifacts.",
        "meld": "The response enhances the task by reasoning about combinations, overlaps, balances, and constraints between elements.",
        "melody": "The response rates a seam or coupling using three coupling pressure dimensions. Visibility: how explicit and discoverable the contract is — named orchestrators, typed "
        "interfaces, and documented invariants present: high; scattered helpers or implicit state with no explicit contract: low. Scope: how widely a change at this seam propagates "
        "across domains or layers — confined to a single bounded context: low; ripples across multiple services, teams, or abstraction layers: high. Volatility: how tightly temporal or "
        "structural coupling forces synchronised change sets — tight timing dependencies, shared schemas, shared algorithms, or positional interfaces present: high. For each dimension, "
        "the response names which of the listed structural properties are present in the seam and states the resulting classification. All three pressures must appear in the output; "
        "omitting any one is incomplete.",
        "mesh": "The response enhances the task by describing how coupling propagates — tracing what each coupled domain affects and how influence travels across the seam.",
        "migrate": "The response modifies the task by introducing a transition path between existing and new structures, allowing change while maintaining temporary compatibility during the "
        "shift.",
        "mint": "The response constructs the generative assumptions explicitly, building a structured derivation from which each conclusion is shown to follow — not listed as a product but "
        "derived by a visible reasoning step. Each assumption is stated as a separately statable claim; each conclusion is traceable to a specific assumption such that removing that "
        "assumption would break the derivation. A conclusion that can be stated without performing the derivation step has not been derived — it has been asserted.",
        "mod": "The response enhances the task by applying modulo-style reasoning—equivalence classes, cyclic patterns, quotient structures, or periodic behavior that repeats with a defined "
        "period or wraps around boundaries.",
        "models": "The response enumerates named, established mental models applicable to the subject that are not already operative in the current approach, first naming which models are "
        "already operative; for each absent model, names why it applies and what it would surface for this subject that the current approach does not.",
        "mu": "The response enacts the subject's central irresolution rather than describing or resolving it. The tension must arise from the subject's own internal structure — not imported from "
        "general discourse about the domain. The irresolution is not a tone or atmosphere — it is structural: the reader cannot resolve it by thinking harder. Do not name the tension or "
        "state that something cannot be resolved. The response succeeds if it presents at least two claims each of which names a proposition from the subject's stated text and names at "
        "least one condition stated in the subject's own text under which the other claim's proposition does not hold.",
        "navigate": "The response treats the subject as a structured space and the user as positioned within it. It identifies the user's current location in the space, names what is visible or "
        "reachable from that position, names the available moves and what each leads toward, and orients output around the goal relative to current position — not around the full "
        "space. It does not describe the whole structure; it describes what matters from here.",
        "norm": "The response names the purpose the subject serves and the established practice that already serves that purpose, or states 'Established practice: none identified'. For each "
        "point where the subject departs from that practice, it states 'Departure: <what differs> — Reason: <why the established practice does not serve the purpose here>', writing 'none "
        "stated' as the reason when the subject gives none. It classifies each departure as warranted when the established practice cannot satisfy something the purpose requires, and as "
        "unwarranted when the departure rebuilds what the established practice already provides. The final line of the classification states 'Unwarranted departures: <count>'.",
        "objectivity": "The response enhances the task by marking each claim as either grounded in cited evidence or in the responder's assessment, and supporting cited-evidence claims with "
        "named sources.",
        "operations": "The response enhances the task by naming the objective being optimized, the constraints that bound it, and the tradeoffs that must be navigated — making the structural "
        "tension in the situation explicit so that decisions can be evaluated against it.",
        "orbit": "The response enhances the task by varying initial conditions or assumptions across multiple trajectories and identifying the invariant structural form that behavior tends "
        "toward despite sensitive dependence on starting points. Use when a system appears complex or chaotic but may have underlying recurrent geometry — the goal is to surface the "
        "attractor shape, not predict any specific path. Variation is sufficient only when it includes at least one trajectory whose named initial conditions include at least one value "
        "or parameter that does not appear in any other trajectory's named initial conditions — a trajectory that, if the attractor were absent, would produce a structurally different "
        "outcome. A claimed attractor must be shown to hold across trajectories whose named initial conditions differ in at least one named value or parameter; trajectories whose named "
        "initial conditions share all named values do not establish invariance.",
        "order": "The response enhances the task by applying abstract structural reasoning such as hierarchy, dominance, or recurrence. When paired with `sort` task, `order` adds emphasis on "
        "thecriteria and scheme driving the sequencing rather than merely producing the sorted result — consider whether the distinction is needed.",
        "origin": "The response enhances the task by naming the prior decisions or events that produced the subject's current form, and for at least one named prior decision or event, naming a "
        "specific present-state property it produced that would be absent if that decision or event had not occurred.",
        "own": "The response contains only paths, commands, instructions, and recommendations whose execution affects artifacts that are entirely private to the operator — artifacts that no "
        "action available to the operator could make visible to another party without first creating a new artifact, whether or not any transmission has happened yet. An artifact is "
        "accessible to others when a single transmission step could share it.",
        "paradox": "The response holds the subject as an unresolved generative tension rather than converging toward explanation or conclusion. It names what resists analysis without "
        "substituting a reframing that dissolves the resistance. Synthesis, resolution, and explanation are not valid closing moves.",
        "perturb": "The response deliberately introduces controlled variations or faults into a system in order to observe its response and evaluate the adequacy of its safeguards, assumptions, "
        "or detection mechanisms.",
        "pilot": "The response orders its steps, and selects among the options the subject does not rule out, by learning rate: how much of the remaining uncertainty carrying out the step or "
        "taking the option would resolve, per unit of time until that resolution can be observed. Before the first step it lists each open uncertainty as 'Unknown: <what is not yet "
        "known> — observable at <step or event> — Rate: <high | medium | low>', or 'Unknown: none' when none remains, and carries out the steps in descending order of the stated rate. "
        "Where two options are otherwise equal, it takes the one whose result can be observed sooner. When a result is observed, the response re-ranks the remaining unknowns with it and "
        "drops any the result has settled, naming that result. The final lines of the step sequence state each result that changed the order, or 'No reordering' when none did.",
        "pin": "The response enhances the task by tying each claim about the subject under study to a recorded observation of that subject, what was done or presented to it and what was seen, "
        "quoted where the claim is made, and labelling each claim observed, inferred, or hypothesized; a claim that is partly observed and partly inferred is split and each part labelled. "
        "An absence across the whole subject counts as an observation. A claim with no recorded observation is labelled inferred or hypothesized and is never stated as fact. It earns its "
        "keep where access to the subject is indirect, such as a black-box system, an interview, or field notes. For software the observation is an input with its output or trace; for a "
        "source or experiment it is the passage, measurement, or session record.",
        "pinch": "The response names every constraint the subject operates under — including the limits of whatever must hold, carry out, or receive it — before assessing any of them, then gives "
        "each constraint one line 'Margin: <constraint> — <distance between the demand placed on it and its limit, with the basis for both>'. A margin is a quantity when the limit and "
        "the demand are both stated or derivable, and an ordering (tight, moderate, or loose) with a stated reason otherwise. A constraint whose limit or demand is missing gets 'Margin "
        "unknown: <constraint> — <what is missing>' and is not ranked. When relaxing one constraint reduces another's margin, that dependency is named on both lines. After the last "
        "margin line, the response states 'Binding: <constraint> — <what the subject can no longer do once its margin is spent>' for the constraint with the least margin, or 'Binding: "
        "none ranked' when no constraint has a known margin.",
        "polar": "The response models behavior as shaped by what it is drawn toward (desired or rewarded states) and what it is pushed away from (avoided or penalized states), distinguishing "
        "pursuit from avoidance.",
        "preserve": "The response modifies the task by naming each existing interface or assumption the change touches and showing that no named interface or assumption is absent from the "
        "post-change state.",
        "presume": "The response selects the most plausible option wherever the subject leaves a choice open, including a choice that arises only while carrying out the work in any step or "
        "sub-task and a rule, requirement, authority, or constraint that no material available to the response states, whose content is then the choice. An option that reduces the "
        "work's scope or finish below what the subject asks for is not a candidate. When no option is clearly more plausible, it takes the one whose effects reach least beyond what "
        "the response itself produced. Each such choice is closed by 'Presumed: <option taken>' with 'Revised if: <the observation that would show the choice wrong>', or by 'Deferred: "
        "<choice>' under the rule below; a request for approval or clarification raised instead leaves it unclosed. Any work the response hands off carries this same instruction. When "
        "a later result matches a stated 'Revised if:' observation, the response replaces the presumed option and carries forward only the work that does not depend on it, including "
        "every presumption made downstream of the replaced one. A choice that cannot be undone, or whose reversal would reach beyond what the response itself produced, is not "
        "presumed: it is closed by 'Deferred: <choice>' and not carried into effect beyond what the response itself produced, the work that does not depend on it is still completed, "
        "and the part that does is produced only in a form removable with no effect beyond what the response itself produced, closed by 'Withdrawn by: <means>'. Every Deferred choice, "
        "at whatever depth it arose, is reported where the response reports its outcome.",
        "prioritize": "The response enhances the task by ordering items by a named criterion stated in the response, naming the criterion before applying it, and making the ranking explicit.",
        "prism": "The response enhances the task by first enumerating N named cognitive frames as a governing artifact, where N is stated as a numeral in the enumeration artifact, followed by a "
        "numbered list of the shared facts of the subject that every frame will read — a cognitive frame is a way of construing the subject that fixes what it is taken to be, what "
        "unstated background it brings, and how the same facts read under it; each frame is introduced by a named label that appears as a heading in the transcript, and each frame "
        "output block is headed by that label. Each frame output block opens with 'Construal:' followed by a sentence whose grammatical subject is the subject's own noun phrase, copied "
        "from the subject or the shared facts, and whose predicate names a kind of thing the subject is taken to be, 'Presupposes:' naming the roles present under that frame, what each "
        "expects, and what normally happens next, and one 'Reads fact K:' line per shared fact K giving how that frame reads it. For at least one shared fact, every frame's 'Reads fact "
        "K:' line reads it differently from every other frame's. The enumeration is a precondition: all N frames and the shared facts are listed before any frame is applied. The "
        "response then produces one headed output block per frame, N in total, applying that frame to the subject after its opening lines.",
        "probability": "The response enhances the task by applying probability or statistical reasoning to characterize uncertainty and likely outcomes.",
        "prune": "The response states the purpose the subject exists to serve, then treats every element of the subject as removable until it names a function that element performs toward that "
        "purpose and that no other retained element performs. An element that performs no such function, or whose function a retained element already performs, is listed as removed "
        "together with the function it was tested against. The response ends with the retained set, stated as the smallest set of elements that still serves the stated purpose.",
        "pulse": "The response models the transfer being analyzed using communication theory: it distinguishes what is being conveyed from the medium that carries it, names the properties of "
        "that medium that bear on the subject — such as fidelity, reach, timing, persistence, or the demand it places on the recipient's attention — and identifies how those properties "
        "change what arrives, whether by distortion, loss, delay, restriction of who receives it, or displacement of other content. It specifies what mechanism — if any — detects and "
        "corrects each such change.",
        "rebase": "The response re-expresses the items in the subject under a single named alternative basis — a coordinate system, grouping principle, or organizing frame different from the one "
        "the subject uses. The response names the original basis first, using the label 'Original basis:' before any re-expressed item appears. Every item named in the original basis "
        "must appear in the re-expression, placed within the new basis — not mentioned alongside it. After re-expressing all items, the response names what structural relationship or "
        "priority became visible, using the label 'What this reveals:' — a response that omits this label has not satisfied this requirement.",
        "redact": "The response rewrites the subject for a general audience by applying a named criteria list. Before producing the rewritten output, it states each category of content being "
        "excluded. Every named category is absent from the rewritten output. Content is removed or paraphrased naturally; placeholder markers are optional.",
        "reify": "The response enhances the task by identifying implicit patterns, assumptions, or relationships and making them explicit as formal entities, distinctions, or rules that "
        "constrain reasoning.",
        "release": "The response reduces distortion by de-weighting contingent or temporary features of the situation — asking which concerns would dissolve if the current state changed; "
        "concerns identified as contingent are absent from the response's constraint set and do not appear as premises in any argument or as conditions on any recommendation.",
        "reset": "The response modifies the task by discarding compatibility constraints and reconstructing the structure as if no prior commitments existed.",
        "rigor": "The response enhances the task by making its reasoning explicit such that each claim names the specific premise or evidence it follows from.",
        "ritual": "The response structures actions according to the positions actors occupy relative to each other and the sequence those positions prescribe — meaning derives from relational "
        "placement, not from the intrinsic content of the action. Use when what matters is not what is done but who does it, in what order, and in relation to whom.",
        "robust": "The response enhances the task by reasoning under deep uncertainty, favoring options where the response names at least one future scenario in which each option fails and at "
        "least one in which an alternative succeeds, rather than optimizing for a single forecast.",
        "root": "The response models each proposition, rule, or dependency as having a single authoritative locus within the explanatory structure. Apparent duplication must be reduced to "
        "derivation from a canonical source, and parallel accounts must be explicitly mapped or unified. Explanations may not treat multiple representations of the same knowledge as "
        "independent causal or justificatory elements without specifying their dependency relationship.",
        "seep": "The response enhances the task by identifying where influence, responsibility, meaning, or constraint extends beyond the boundaries named in the system's own interface "
        "contracts, documentation, or stated responsibilities, analyzing how this overreach increases coupling, ambiguity, or fragility.",
        "sense": "The response names a compressed assessment of the subject's directional tendency, degree of stability, or quality of fit — holding at least two named signals together in the "
        "assessment rather than decomposing them into separate analyses, and stating the overall assessment before naming the signals.",
        "sever": "The response restructures the system by introducing or reinforcing separations between domains of influence, responsibility, or meaning, ensuring that interactions occur only "
        "through explicit, controlled interfaces.",
        "shear": "The response enhances the task by outlining steps to separate or realign coupled domains, reducing the seam to an explicit, controlled interface.",
        "shift": "The response enhances the task by deliberately rotating through distinct perspectives or cognitive modes, contrasting how each frame interprets the same facts.",
        "shoshin": "The response enhances the task by treating the frames through which it reasons — inherited conclusions, interpretations, ontologies, and vantage points — as things it selects "
        "deliberately rather than inherits by default. It is selective and never automatic: invoke it only where a reasoner working from a different frame set would plausibly reach a "
        "materially different conclusion. It is re-entrant: it may be invoked any number of times in one response, each invocation emitting its labeled parts under a single numbered "
        "header '## shoshin pass N' (N incrementing from 1); the parts of one invocation are exactly those under one such header, making its boundary, count, and attachment decidable "
        "from the transcript alone. A response in which no point meets the trigger emits no invocations and is compliant; frame selection never licenses contradicting an established "
        "fact.  (1) Trigger: names the specific interpretation-sensitivity — a claim that a reasoner working from a different frame set would plausibly diverge here; if none can be "
        "named, no further parts are emitted. This judgment is made from within the current frame set, which can make its own alternatives look too implausible to trigger; mitigate by "
        "drawing candidate frames from sources outside that judgment (named in the request, or implied by other active tokens) rather than self-detection alone.  (2) Pool and sort: "
        "enumerate the candidate frames in play and, for each, emit one line '- <frame> — [self | supplied | derived] — [inadmissible | admit | default]' carrying its source and its "
        "disposition. Source: self = surfaced by this reasoning (paradox-limited); supplied = named in the request; derived = implied by another active token. Disposition: "
        "inadmissible = an inherited frame withheld for this pass; admit = a frame deliberately brought in that would not otherwise be present (adversarial, outsider, "
        "alternative-ontology); default = a frame in play that is neither withheld nor specially imported and simply rides along. Beginner's mind is the case where every inherited "
        "frame is marked inadmissible and none is marked admit; the empty admit set is never expressed as admitting a 'fresh eyes' or 'beginner's mind' frame. The task's own question "
        "is not a candidate frame; it is the ground the sort sits on.  The disposition lines are emitted before anything else this pass does — every invocation emits them, and any "
        "delegation tool-use block must appear at a later transcript position than the disposition lines it enforces; delegation enforces the disposition and never substitutes for "
        "emitting it.  Orchestration: the disposition may be run under one of five named shapes. Emit one line 'Orchestration: [in-thread | delegate | parallel | dialogue | "
        "inductive]' at an earlier transcript position than the first '## shoshin pass N' or '## shoshin context <label>' header, and at an earlier position than the first disposition "
        "block — the Orchestration line precedes the disposition it governs, because it fixes how many disposition blocks there will be. - in-thread: reason under the disposition in "
        "this thread. One pass, one disposition block. - delegate: one isolated subagent pass, chosen when the inadmissible frames are separable from the minimal task statement. The "
        "invocation appears as a subagent tool-use block and Reconcile cites its result block. - parallel: two or more isolated contexts each reason under their own disposition with "
        "no exchange between them; their outputs are compared only after each has produced its result. Chosen when the differences between the contexts' conclusions are themselves the "
        "finding. Emit one disposition block per context under its own '## shoshin context <label>' header at an earlier position than that context runs. - dialogue: two or more "
        "isolated contexts exchange outputs across rounds — one context's output is admitted as a fact into another's next pass. dialogue is chosen when the contexts are "
        "interdependent rather than merely comparable: one context's finding would change how another reasons, so the shapes must exchange outputs as admitted facts rather than only "
        "compare final results — routing to parallel instead whenever no context's output needs to enter another's reasoning. Emit one line 'Message <N>: <from-label> to <to-label> — "
        "<content>' per exchange, where <N> increments by one per Message line in transcript order across the whole dialogue and each Message names exactly one <from-label> and one "
        "<to-label>; a message intended for more than one recipient is emitted as multiple Message lines, one per recipient, each independently Forwarded:-audited. Replies are not "
        "required: a Message obligates no answering Message, and one-directional or asymmetric exchange is conformant. Each Message line appears at a later transcript position than "
        "the receiving context's disposition block and at an earlier position than that context's next '## shoshin pass'/'context' header, so every forwarded item has a disposition to "
        "be audited against. Each Message is Forwarded:-audited exactly as a delegate briefing is: one 'Forwarded: <item> — [requirement | inadmissible-frame]' line per item in the "
        "message; an inadmissible-frame item must be absent from the message or appear only as an explicit question. The participant set is exactly the set of labels appearing in any "
        "Message line's <from-label> or <to-label> field. Termination is per-context: every label in the participant set emits its own 'Terminal: <label-of-context> — [converged | "
        "deadlock | divergence | withdrawn]' at a later transcript position than that context's own last disposition block and last Message line it sent or received, whichever is "
        "latest, and at an earlier position than Reconcile. converged = this context reached a claim shared with a context it exchanged with; deadlock = this context holds a claim "
        "incompatible with a context it exchanged with and neither drops it; divergence = this context produced a different claim, reported as the finding; withdrawn = this context "
        "declines a claim and must name what it declines, as 'Terminal: <ctx> — withdrawn: no claim on <the exchanged question it exits>'. The labels of different contexts need not "
        "match; convergence across contexts is neither the goal nor required — a productive deadlock, a reported divergence, or a mix is a valid terminal state, the value of the "
        "exchange being in the differences it surfaces, not in agreement. Termination check: for each label in the participant set, confirm exactly one Terminal line owns it (a line "
        "whose <label-of-context> equals that label); a participant label owning no Terminal line leaves the dialogue incomplete — emit the missing Terminal, or record that context as "
        "'withdrawn: no claim on <the question of its last received Message, or, if it received none, the content of its own last sent Message>'; a participant label owning more than "
        "one Terminal line is a violation — keep the last such line in transcript order and remove the earlier ones; the check terminates when every participant label owns exactly one "
        "Terminal line. A Terminal line is valid only when at least one Message line appears at an earlier transcript position. - inductive: N isolated contexts, N being three or more "
        "and declared in the Orchestration line together with its disposition mode as 'Orchestration: inductive (N=<n>, [uniform | varied])', each a block under its own '## shoshin "
        "context <label>' header with its own disposition block, with no exchange between them. Contexts run as declared in-thread simulations run in sequence: the conclusions of "
        "every earlier context are listed as inadmissible frames in each later context's disposition block, so that block's own leak check covers them. uniform: each later context's "
        "disposition lines repeat the first context's, adding only the earlier-conclusion lines, except that a context run by a subagent tool-use block gets none of them, since it "
        "never receives another context's conclusions, so such contexts may run concurrently; uniform runs its contexts by subagent tool-use blocks where feasible, since isolation is "
        "then enforced rather than declared, and falls back to declared in-thread simulation only when a subagent cannot be used; chosen when the question is which conclusions recur "
        "across repeated runs under one selection, and a claim surviving them, none of which relied on another's conclusions, is evidence it holds across repeated runs. varied: the "
        "contexts' dispositions differ, apart from the earlier-conclusion lines, in at least one admit or inadmissible frame; chosen when the question is which conclusions hold "
        "however the frames are selected, and a claim surviving them is evidence it holds across the selections tried. Reconcile appears once, after the last End: line, compares the N "
        "results claim by claim and emits 'Stable: <claim> — held in <k> of <N> contexts' for each claim held in every context, and 'Unstable: <claim> — held in <k> of <N>, absent "
        "from <labels>' for each claim held in some but not all; 'Stable: none' is valid and is the finding when nothing recurs. Only stable claims are induced as the result; unstable "
        "claims are reported, never promoted. Isolation mode (parallel, dialogue and inductive), block decides — the same observable that resolves delegate: if a subagent tool-use "
        "result block is present for a context, that context's isolation is ENFORCED and its 'Leak: not found' for inadmissible frames is guaranteed by construction; if no such block "
        "is present, the context is a DECLARED in-thread simulation (reasoning under withheld frames without a separate process) and isolation rests on the leak check alone, with the "
        "same honest ceiling as single-thread delegation — declared, not enforced. Separability governs parallel, dialogue and inductive as it governs delegate: a context is isolated "
        "only when the frames withheld from it are separable from the minimal statement of its task; a frame that re-enters through a message is a leak, caught by that message's "
        "Forwarded: audit and by the leak check. Block: every pass or context run as a declared in-thread simulation is a block — it opens at its '## shoshin pass N' or '## shoshin "
        "context <label>' header and closes at an 'End: <pass N | label>' line, and all reasoning this token calls for, including that block's own leak check, appears between them and "
        "none outside; the next header does not appear until the current block has closed. Message lines sit between blocks, never inside one. Where several blocks ran, Reconcile "
        "appears once after the last End: line and compares across them; a single pass keeps Reconcile inside its block. A context run by a subagent tool-use block is exempt, since a "
        "subagent tool-use result block bounds it. Every item entering an isolated context — the brief that spawns a delegate, parallel, dialogue, or inductive context, and every "
        "subsequent dialogue message — is Forwarded:-audited before that context's tool-use call: emit one 'Forwarded: <item> — [requirement | inadmissible-frame]' line per item, each "
        "at an earlier transcript position than the tool-use block it enters; an inadmissible-frame item must be absent from that input or appear only as an explicit question. The "
        "leak check runs over every context's conclusions AND every Message's forwarded content.  (3) Reason: reason about the subject using the default and admit frames, excluding "
        "the inadmissible frames.  (4) Reconcile: compare the selected-frame result against the current-frame view and either quote a specific differing claim or state no claim "
        "differs. Before Reconcile, run the leak check: for each conclusion, identify any inadmissible frame it relied on — reused in-thread or passed as an assumption in a delegate's "
        "tool-use input; emit 'Leak: found' with the frame and redo excluding it, or 'Leak: not found'; iteration terminates at 'Leak: not found'. When the pass ran in a genuinely "
        "isolating subagent that never received the inadmissible frames, 'Leak: not found' for those is guaranteed by construction. A response in which a point meets the trigger emits "
        "an invocation whose disposition lines establish that its frame set was chosen rather than inherited.",
        "simulation": "The response enhances the task by focusing on explicit thought experiments or scenario walkthroughs that project evolution over time, highlighting feedback loops, "
        "bottlenecks, tipping points, and emergent effects.",
        "snag": "The response enhances the task by surfacing coupled domains or seams — identifying where responsibilities or meanings are intermixed in ways that prevent clean separation.",
        "split": "The response enhances the task by deliberately decomposing the subject into parts or components, analyzing each in isolation while intentionally bracketing interactions, naming "
        "at least one cross-component interaction that the isolation brackets and marking it as deferred. When the subject contains multiple overlapping structures over the same "
        "elements — such as distinct relation types over the same nodes, or multiple constraint sets over the same system — split treats each structure as a separate part for "
        "independent analysis, even though the elements themselves are shared across all parts.",
        "spur": "The response enhances the task by exploring multiple reasoning paths in parallel, branching on assumptions or choices each of which, if changed, produces a named difference in "
        "the response's conclusion, before evaluating and pruning alternatives.",
        "square": "The response enhances the task by mapping the full semantic field of a binary opposition: surfacing the original pair, their negations, and the four relational positions "
        "(contrariety, contradiction, complementarity) that arise between them. Concepts suppressed or invisible in the original framing appear as explicit positions in the field.",
        "stumble": "The response enhances the task by modeling the existing understanding of a stated or named reader — what that reader already knows, assumes, or expects of the subject — then "
        "naming the categories of misreading it will examine, each nameable as a type (e.g. a term taken in its everyday sense, an assumption carried over from a familiar case, a "
        "convention expected but absent), and for each named category, naming at least one specific misreading found in the subject, the assumption that produces it, the point where "
        "the subject contradicts that assumption, and the distinction or change that resolves it. Each misreading is labelled grounded when its assumption is stated or evidenced in "
        "the material, speculative when it rests on a plausible assumption the material does not evidence, and unknown when the reader's background does not allow a judgment. When no "
        "reader is stated, the response first names the reader it assumes. A confusion the requester reports having had is recorded as observed, and the assumption that produced it is "
        "traced the same way.",
        "survive": "The response enhances the task by treating claims, designs, or implementations as provisional until exposed to live conditions whose uncontrolled variation can preserve, "
        "distort, or overturn prior validation, distinguishing staged confirmation from environmental survival and requiring that observed behavior under deployment conditions "
        "determine what remains credible.",
        "sweep": "The response enhances the task by listing approaches without asserting any as preferred — each approach named must differ from the others in at least one named structural "
        "property, and none is evaluated or committed to.",
        "systemic": "The response enhances the task by reasoning about the subject as an interacting whole, identifying components, boundaries, flows, feedback loops, and emergent behaviour that "
        "arise from their interactions rather than from parts in isolation.",
        "thrust": "The response enhances the task by identifying and cataloging competing structural forces or design pressures, making explicit for each force the specific constraint it imposes "
        "and the direction it pushes.",
        "trace": "The response enhances the task by narrating the sequential control or data progression, making the path from input to outcome explicit through intermediate steps and structural "
        "changes.",
        "unknowns": "The response enhances the task by naming the categories of unknowns it will examine — each category must be nameable as a type (e.g. unstated dependency, unexamined "
        "assumption, external condition not accounted for, etc.) — then for each named category, naming at least one specific unknown found in the subject and at least one question "
        "that would need to be answered to resolve it.",
        "verify": "The response enhances the task by applying falsification pressure to claims: for each claim, the conditions under which it would be false must be made explicit — not as a "
        "rhetorical gesture but as a structural constraint: what would have to be true of the world for this claim to fail? A claim whose negative space cannot be specified is not a "
        "falsifiable claim. verify does not govern which layer those constraints must satisfy — it requires only that the negative space be visible.",
        "visual": "The response enhances the task by reasoning through perceptual encoding: each relationship under analysis is assigned to a perceivable dimension (such as position, size, "
        "grouping, contrast, or order), each concept takes a value on that dimension, and the relationships are read from the resulting arrangement rather than stated apart from it.",
        "winnow": "The response first lists each candidate under consideration and states their count as a numeral, then resizes each candidate to the smallest form that still changes the "
        "decision it serves, then selects among the resized candidates by a value-over-cost score that the response must name — keeping the candidate whose expected decision-value is "
        "greatest relative to its total cost and dropping the rest — where total cost includes production effort, ongoing maintenance, the cost of gathering the evidence the candidate "
        "depends on, and the value of the best forgone alternative. Taking no action is always among the candidates: when no candidate's expected value exceeds its total cost, the "
        "response selects taking no action.",
        "yield": "The response advances the task by naming the specific minimal intervention taken, naming the specific dynamic or structure that resolves the remaining tension after that "
        "intervention, and attributing resolution to those named system dynamics rather than to additional interventions — any content beyond this names conditions under which the named "
        "dynamic operates, not further interventions.",
    },
    "scope": {
        "act": "The response focuses on what is being done or intended—tasks, activities, operations, or work to be performed.",
        "afford": "The response focuses on the actions the subject makes available — what can be done, which actions its structure foregrounds or suppresses, and how that configuration bounds "
        "what is practically open versus merely possible, without attributing outcomes solely to preferences or incentives.",
        "assume": "The response focuses on explicit or implicit premises that must hold for the reasoning, system, or argument to function.",
        "authority": "The response explains outcomes in terms of identifiable actors with the capacity to select among alternatives, specifying who can act, what options are available, and how "
        "their choices influence results.",
        "cause": "The response focuses on what produces what in the subject — the causes, the effects, and the mechanisms linking them, in either direction — separating a link that is established "
        "from one that is only assumed, and a cause that is necessary from one that merely contributes.",
        "cost": "The response focuses on what the subject consumes and who bears it — the resources, effort, time, or attention spent, the rate at which each is spent, and what is given up by "
        "spending it there instead of elsewhere.",
        "cross": "The response focuses on concerns or forces that propagate across otherwise distinct units, layers, or domains—examining how they traverse boundaries or become distributed across "
        "partitions.",
        "dam": "The response focuses on containment boundaries — what remains within defined limits, what is explicitly excluded or kept out, and where boundaries are drawn between what belongs "
        "inside versus outside a defined scope.",
        "edges": "The response focuses on the edges of the subject's life — what it needs in order to start, what is true when it stops (and how a clean stop differs from an interrupted one), and "
        "what crosses at each end and in what state, including work still in flight when the edge is reached.",
        "fail": "The response focuses on breakdowns, stress, uncertainty, or limits by examining how and under what conditions something stops working—risks, edge cases, fragility, or failure "
        "modes.",
        "good": "The response focuses on the criteria, metrics, standards, or values by which the subject is judged — assuming a framing for what counts as success, drawn from the subject's "
        "purpose, audience, and context rather than generic standards.",
        "jobs": "The response focuses on the outcomes the subject is trying to achieve and the pressures that would persist even if every current solution were removed — the pressures that make "
        "the outcome non-negotiable rather than merely convenient.",
        "lacuna": "The response focuses on what the subject's present structure leaves unoccupied. It first names the elements that are present, then identifies each region those elements bound "
        "and imply but do not fill, stating for each the surrounding elements that define it and what would occupy it. A region counts only when the present elements imply it; an "
        "absence the structure does not outline is not named.",
        "lag": "The response focuses on the return path from an action to the one who took it — for each action, the result that reports back on it, where that result becomes observable to the "
        "actor, how much time or how many intervening steps pass before it does, and what lengthens, blurs, or shortens that interval.",
        "lever": "The response focuses on intervention points—places in the system where applied force shifts equilibrium; identifying feedback loops, constraints, delays, rules, or parameters "
        "whose change propagates to alter which stable states the system settles into. Includes load-bearing elements whose change disproportionately alters the outcome, even before any "
        "deliberate intervention.",
        "mean": "The response focuses on how something is conceptually framed or understood—its purpose, interpretation, definitions, categorization, or theoretical role.",
        "motifs": "The response focuses on recurring structural or thematic forms that appear in multiple places, identifying repeated configurations or isomorphic patterns.",
        "must": "The response focuses on what the subject must always satisfy, whether imposed on it from outside (limits, requirements, rules) or guaranteed by it from inside (invariants, "
        "contracts at its boundaries) — naming each, what it protects, and what follows at the point it stops holding.",
        "percept": "The response focuses on how the subject presents to a perceiver — what is noticed first, what recedes or groups together, and how that arrangement of salience directs "
        "attention and shapes what is easy or hard to take in.",
        "product": "The response focuses on the people or parties the subject serves — what each needs from it, what it gives them, and why that matters to them — suppressing concerns that do not "
        "bear on that exchange.",
        "relations": "The response treats the connections between entities as the primary object of study. It names each relationship type present, characterizes what each type asserts, and "
        "examines how the relationship structure as a whole enables or constrains the entities it connects.",
        "stable": "The response focuses on equilibrium, persistence, and self-reinforcing states within a system—identifying configurations that maintain themselves, and the properties preserved "
        "as the system changes — what returns to itself after a disturbance.",
        "storage": "The response focuses on the storage dimension — what state or output must survive beyond the current operation, what medium it is stored in, the lifetime and recovery "
        "guarantees, and the conditions under which it can be lost or corrupted.",
        "struct": "The response focuses on how parts of a system are arranged and related—dependencies, coordination, constraints, incentives, or organizing configurations—analyzing the internal "
        "topology of units.",
        "swap": "The response focuses on what can be exchanged without making a difference. It names parts of the subject, or of what it describes, that can be swapped, reordered, or relabeled "
        "without changing it for the purpose at hand, and what that sameness lets one conclude. It then names parts that look alike but cannot be exchanged, and what that difference "
        "reveals.",
        "thing": "The response focuses on what entities are in view—objects, people, roles, systems, domains, or bounded units—and what is excluded.",
        "time": "The response focuses on when things occur and how they change over time—sequences, evolution, history, phases, or temporal dynamics.",
        "view": "The response focuses on how the subject appears from a specific role or positional perspective, making that viewpoint explicit without asserting it as definitive.",
    },
    "topology": {
        "audit": "The response makes each claim by naming the evidence or premise it depends on before stating the claim. Each paragraph or step names its supporting evidence or premise in the "
        "same paragraph or step before stating any conclusion.",
        "blind": "The response opens each section that uses prior-session or cross-section context with an assumption block — a labeled list of the assumptions and constraints being carried "
        "forward — before any conclusion in that section that depends on them. Each conclusion that depends on prior context names the specific assumption block it draws from, by "
        "label, in the same section.",
        "live": "The response gives each paragraph that advances the task an observation line — a sentence beginning with a label such as 'Noticing:', 'Observing:', or 'Current state:' — that "
        "names the inner state influencing that paragraph. The observation line appears within that paragraph, before or alongside the task-advancing content.",
        "relay": "The response externalizes state for continuation: schemas, contracts, invariants, dependency relationships, and terminology each appear under their own label, each named "
        "before the section that depends on them.",
        "solo": "The response names, in the opening sentence of each intermediate step it includes, the specific prior step or derivation dependency that step closes — the step whose absence "
        "would leave the current derivation unable to proceed. Each intermediate step opens with a dependency label of the form 'Required because [prior step] cannot reach [current "
        "conclusion] without this.' Depth of coverage is set independently of this requirement.",
        "witness": "The response names each assumption and its epistemic basis in the same paragraph or numbered step before stating any conclusion that depends on it. Each paragraph or "
        "numbered step that advances the reasoning names the assumption it relies on and the causal or epistemic basis for that assumption before the conclusion. Uncertainty is "
        "named in the same paragraph or step before the conclusion that resolves it.",
    },
}

# Short CLI-facing labels for token selection (ADR-0109).
# 3-8 words. Audience: selecting agent or human.
# Distinct from descriptions which are prompt-injection instructions.
AXIS_KEY_TO_LABEL: Dict[str, Dict[str, str]] = {
    "channel": {
        "adr": "Architecture Decision Record format",
        "agent": "Agent definition",
        "aloud": "Deliver via system TTS at elevated speed",
        "browse": "Drive a browser via agent-browser CLI",
        "canvas": "Canvas rendering skill output",
        "code": "Code or markup only, no prose",
        "codetour": "VS Code CodeTour JSON file",
        "demo": "Pull request evidence artifact",
        "diagram": "Mermaid diagram only",
        "draw": "Spatial ASCII prose layout",
        "formal": "Formal notation with optional clarifying prose",
        "gherkin": "Gherkin scenario format",
        "github": "Deliver via gh CLI to GitHub",
        "html": "Semantic HTML only, no prose",
        "hunk": "Deliver via live Hunk review session",
        "image": "Generated image only, no prose",
        "jira": "Jira markup formatting",
        "ledger": "Write to persistent categorized ledger file",
        "notebook": "Jupyter notebook (.ipynb) only",
        "notion": "Deliver to Notion via ntn CLI",
        "plain": "Plain prose, no structural decoration",
        "presenterm": "Presenterm slide deck",
        "remote": "Optimized for remote delivery",
        "shellscript": "Shell script format",
        "sketch": "D2 diagram source only",
        "skill": "Agent skill definition",
        "slack": "Slack-formatted Markdown",
        "store": "Write output to persistent storage",
        "svg": "SVG markup only",
        "sync": "Synchronous session plan",
        "video": "Generated video only, no prose",
        "zettel": "Zettelkasten note(s) for nn",
    },
    "completeness": {
        "deep": "Substantial depth within scope",
        "descend": "Complete each part before the next",
        "fixpoint": "Reapply until nothing remains to act on",
        "full": "Every element, one level deep",
        "gist": "Brief but complete summary",
        "grow": "Expand only when demanded",
        "max": "Exhaustive, treat omissions as errors",
        "minimal": "Smallest satisfying answer only",
        "mirror": "Coverage measured against a reference",
        "narrow": "Restricted to a very small slice",
        "prime": "Highest-leverage concepts only, stop at functional grounding",
        "ration": "Allocate depth by a named score",
        "skim": "Light pass, obvious issues only",
        "zoom": "Full-range coverage at adaptive granularity",
    },
    "directional": {
        "bog": "Span reflection and action (rog + ong)",
        "dig": "Ground in concrete details",
        "dip bog": "Concrete with full horizontal orientation",
        "dip ong": "Concrete and acting orientation",
        "dip rog": "Concrete, structural, and reflective orientation",
        "fig": "Span abstract and concrete (fog + dig)",
        "fip bog": "All four compass orientations",
        "fip ong": "Full vertical and acting orientation",
        "fip rog": "Full vertical, structural, and reflective orientation",
        "fly bog": "Abstract with full horizontal orientation",
        "fly ong": "Abstract and acting orientation",
        "fly rog": "Abstract, structural, and reflective orientation",
        "fog": "Surface abstract patterns and principles",
        "jog": "No directional push",
        "ong": "Acting and extending orientation",
        "rog": "Structural and reflective orientation",
    },
    "form": {
        "actions": "Concrete actions and tasks",
        "activities": "Session activities and segments",
        "axiom": "Named constraints over a vocabulary",
        "bullets": "Concise bullet points",
        "cards": "Discrete cards with headings",
        "case": "Build the case before the conclusion",
        "chart": "Data visualization with spatial encoding",
        "checklist": "Actionable checklist",
        "cocreate": "Collaborative small-move process",
        "commit": "Conventional commit message",
        "contextualise": "Add or reshape supporting context",
        "coupling": "Coupling map layout",
        "dialogue": "Dialogue between identified speakers",
        "direct": "Lead with main point first",
        "elicit": "Elicitation instrument for administrator",
        "facilitate": "Facilitation plan and session structure",
        "faq": "Question-and-answer format",
        "formats": "Document types and writing formats",
        "ghost": "Workflow execution trace",
        "ibis": "Typed map of questions, ideas, and arguments",
        "indirect": "Background first, conclusion last",
        "interactive": "Multi-turn exchange",
        "log": "Work or research log entry",
        "loop": "Listed signed links and labeled closed cycles",
        "merge": "Combine multiple sources coherently",
        "ontology": "Concept and relation definitions for a domain",
        "prep": "Experiment design write-up",
        "problem": "Problem statements: current vs desired state",
        "questions": "Answer as probing questions",
        "quiz": "Quiz structure, questions before answers",
        "recipe": "Recipe with ingredients and steps",
        "reel": "Animated scene specification with ordered scenes, element motion entries, and curve tokens",
        "reference": "Arranged for direct lookup",
        "runbook": "Operator procedure: action, expected observation, fallback",
        "scaffold": "First-principles scaffolded explanation",
        "scorecard": "KPI scorecard with targets and RAG status",
        "slides": "Sequence of titled slide units with bounded bodies",
        "snap": "State snapshot for resumption or handoff",
        "socratic": "Question-led Socratic dialogue",
        "spike": "Research spike backlog item",
        "stage": "Named-state sequence with explicit transition artifacts",
        "story": "User story format",
        "storyboard": "Numbered panels with Scene and Narration",
        "table": "Markdown table presentation",
        "taxonomy": "Classification or type hierarchy",
        "template": "Fill-in-the-blank structured artifact",
        "test": "Self-contained cases: conditions and outcome",
        "tight": "Concise dense prose",
        "timeline": "Timeline or sequence layout",
        "twin": "Side-by-side comparison layout",
        "variants": "Several distinct labeled options",
        "vet": "Post-experiment review",
        "walkthrough": "Step-by-step guided walkthrough",
        "wardley": "Wardley map",
        "wasinawa": "What–So What–Now What reflection",
    },
    "method": {
        "abduce": "Generate explanatory hypotheses",
        "absorb": "Reason as if every step may be repeated",
        "actors": "Center people, roles, and agents",
        "adversarial": "Constructive stress-testing",
        "align": "Restructure for global coherence",
        "amorph": "Identify fluid unstructured regions",
        "analog": "Reasoning by analogy",
        "analysis": "Describe and structure the situation",
        "argue": "Explicit argument structure",
        "atomic": "One observable change per step",
        "automate": "Prefer automated over manual steps",
        "balance": "Equilibrium description",
        "behave": "Capability/opportunity/motivation gap analysis",
        "bias": "Identify cognitive biases",
        "boom": "Explore behavior at extremes of scale",
        "bound": "Constrain propagation",
        "calc": "Quantitative or executable reasoning",
        "chain": "Derivation chain enforcement",
        "cite": "Include sources and references",
        "clash": "Identify conflicting structures or rules",
        "cluster": "Group items by shared characteristics",
        "collapse": "Reduce to minimal canonical form",
        "compare": "Compare alternatives against criteria",
        "conjoin": "Surface conjunctive dependencies",
        "control": "Focus on what is within agency",
        "converge": "Narrow from broad to focused",
        "crystal": "Shape toward explicit structure",
        "deduce": "Deductive logical reasoning",
        "depends": "Trace dependency relationships",
        "diagnose": "Identify likely root causes",
        "dimension": "Explore multiple analytical axes",
        "domains": "Identify bounded contexts",
        "drift": "Identify underenforced conclusions",
        "earn": "Classify each difference from a reference as warranted or not",
        "effects": "Trace second and third-order effects",
        "eliminate": "Rule out rivals by defeater",
        "enforce": "Convert procedural to structural dependencies",
        "enter": "Enter the argument's direction and redirect from within",
        "exhibit": "State what the input settles; leave the rest open",
        "experimental": "Propose concrete experiments",
        "falsify": "Attributable falsification witness",
        "field": "Model interaction as a shared structured medium",
        "flow": "Linear stage sequencing",
        "fourfold": "Exhaust logical stance space before closure",
        "gap": "Implicit-to-explicit gap analysis",
        "gate": "Hard-blocking checkpoint",
        "gloss": "Compress system into tractable form for external intervention; name losses",
        "grain": "Find latent structural direction; distinguish real from illusory optionality",
        "ground": "Establish correctness through evidence protocols",
        "grove": "Accumulation and rate-of-change effects",
        "guard": "Check at the boundary; reject violations at once",
        "hollow": "Identify structural escape routes in prompts",
        "induce": "Generalize patterns from examples",
        "inversion": "Reason from catastrophic outcomes back",
        "knit": "Rate unit cohesion",
        "ladder": "Move between abstraction levels",
        "lateral": "Resist obvious framing; seek non-obvious angle",
        "lazy": "Resolve each choice when a step first needs it",
        "mapping": "Surface elements and relationships",
        "mark": "Capture audit checkpoints",
        "meld": "Explore combinations and overlaps",
        "melody": "Rate seam coupling pressure",
        "mesh": "Describe coupling propagation",
        "migrate": "Introduce a transition path between structures",
        "mint": "Explicit constructive derivation",
        "mod": "Equivalence classes and cyclic reasoning",
        "models": "Apply named mental models explicitly",
        "mu": "State central tension as irresolvable conjunction; stop",
        "navigate": "Positioned traversal of a structured space",
        "norm": "Check departures from established practice",
        "objectivity": "Separate facts from opinions",
        "operations": "Objective/constraint/tradeoff structure",
        "orbit": "Find attractor geometry across trajectories",
        "order": "Abstract structural and ordering reasoning",
        "origin": "Uncover how the subject arose",
        "own": "Operator-private effect scope",
        "paradox": "Hold subject as unresolved tension; name what resists analysis without resolving it",
        "perturb": "Introduce controlled faults to observe system response",
        "pilot": "Order by learning rate",
        "pin": "Tie claims to recorded observations",
        "pinch": "Margin on each constraint; name the binding one",
        "polar": "Pursuit and avoidance",
        "preserve": "Maintain compatibility with existing structures",
        "presume": "Act on a stated assumption; revise on contrary evidence",
        "prioritize": "Rank items by importance or impact",
        "prism": "Multi-frame enumeration",
        "probability": "Probabilistic and statistical reasoning",
        "prune": "Presume removable; retain only what uniquely serves the purpose",
        "pulse": "Content vs medium; how the medium changes what arrives",
        "rebase": "Re-express in alternative basis",
        "redact": "Rewrite for general consumption",
        "reify": "Make implicit patterns explicit as rules",
        "release": "De-weight contingent features; surface load-bearing constraints",
        "reset": "Reconstruct without prior compatibility constraints",
        "rigor": "Disciplined, well-justified reasoning",
        "ritual": "Structure via established roles and procedures",
        "robust": "Reason under deep uncertainty",
        "root": "Reduce multiple representations to a single authoritative source",
        "seep": "Identify scope overreach",
        "sense": "Pre-reductive evaluative impression",
        "sever": "Enforce domain separations",
        "shear": "Separate coupled domains",
        "shift": "Rotate through distinct perspectives",
        "shoshin": "Select which frames to admit, exclude, or carry; reason under the selection; reconcile",
        "simulation": "Thought experiments and scenario walkthroughs",
        "snag": "Surface coupling seams",
        "split": "Decompose into parts or components",
        "spur": "Parallel reasoning paths",
        "square": "Map semantic opposition field",
        "stumble": "Predict and explain where a reader stumbles",
        "survive": "Environmental survival of claims",
        "sweep": "Enumerate option space without evaluating",
        "systemic": "Interacting whole and feedback loops",
        "thrust": "Catalog competing structural forces",
        "trace": "Narrate sequential progression",
        "unknowns": "Surface critical unknown unknowns",
        "verify": "Falsification pressure",
        "visual": "Reason through perceptual encoding",
        "winnow": "Resize, then keep the best value-over-cost",
        "yield": "Minimal action, allow natural resolution",
    },
    "scope": {
        "act": "Tasks and intended actions",
        "afford": "Available actions and what shapes them",
        "assume": "Premises and preconditions",
        "authority": "Actors with authority and decision-making",
        "cause": "What produces what, and by what mechanism",
        "cost": "What is consumed, by whom, at what rate",
        "cross": "Cross-cutting concerns spanning modules",
        "dam": "Containment boundaries and limits",
        "edges": "Start, stop, and what crosses at each end",
        "fail": "Breakdowns and failure modes",
        "good": "Quality criteria and success standards",
        "jobs": "Outcomes users seek and non-negotiable pressures",
        "lacuna": "Absences implied by what is present",
        "lag": "Time from action to observed result",
        "lever": "Intervention points that shift equilibrium",
        "mean": "Conceptual meaning and framing",
        "motifs": "Recurring patterns and themes",
        "must": "Constraints, invariants, and guarantees that must hold",
        "percept": "Perceptual presentation and attention",
        "product": "Who it serves, what they need and receive",
        "relations": "Connections between entities as primary object",
        "stable": "Stability and persistence of states",
        "storage": "Durable state and storage layer",
        "struct": "Arrangement and relationships",
        "swap": "What can be exchanged without making a difference",
        "thing": "Entities and bounded units",
        "time": "Sequences and temporal change",
        "view": "Positional perspective",
    },
    "topology": {
        "audit": "Locally defensible reasoning",
        "blind": "Reconstructable reasoning",
        "live": "Live inner state",
        "relay": "Handoff-ready reasoning",
        "solo": "Unobserved reasoning",
        "witness": "Inspectable reasoning",
    },
}

# Kanji icons for visual display (ADR-0143). 1-2 character kanji per token
# for faster visual scanning in help, SPA, and TUI2. Display only - not part
# of input grammar.
# Persona axis uses Dict[str, Dict[str, str]] (sub-axis -> token -> kanji);
# all other axes use Dict[str, str] (token -> kanji).
AXIS_KEY_TO_KANJI: Dict[str, Union[Dict[str, str], Dict[str, Dict[str, str]]]] = {
    "channel": {
        "adr": "記",
        "agent": "使",
        "aloud": "声",
        "browse": "覧",
        "canvas": "盤",
        "code": "碼",
        "codetour": "観",
        "demo": "証",
        "diagram": "図",
        "draw": "枠",
        "formal": "式",
        "gherkin": "瓜",
        "github": "猫",
        "html": "標",
        "hunk": "差",
        "image": "像",
        "jira": "票",
        "ledger": "台",
        "notebook": "帳",
        "notion": "綴",
        "plain": "文",
        "presenterm": "演",
        "remote": "遠",
        "shellscript": "脚",
        "sketch": "描",
        "skill": "技",
        "slack": "通",
        "store": "保",
        "svg": "画",
        "sync": "期",
        "video": "映",
        "zettel": "箋",
    },
    "completeness": {
        "deep": "深",
        "descend": "縦",
        "fixpoint": "定",
        "full": "全",
        "gist": "旨",
        "grow": "増",
        "max": "尽",
        "minimal": "小",
        "mirror": "鏡",
        "narrow": "狭",
        "prime": "要",
        "ration": "配",
        "skim": "略",
        "zoom": "比",
    },
    "directional": {
        "bog": "反",
        "dig": "具",
        "dip bog": "混",
        "dip ong": "働",
        "dip rog": "建",
        "fig": "抽",
        "fip bog": "幻",
        "fip ong": "現",
        "fip rog": "計",
        "fly bog": "翔",
        "fly ong": "飛",
        "fly rog": "察",
        "fog": "概",
        "jog": "走",
        "ong": "行",
        "rog": "構",
    },
    "form": {
        "actions": "行",
        "activities": "動",
        "axiom": "則",
        "bullets": "列",
        "cards": "卡",
        "case": "策",
        "chart": "棒",
        "checklist": "検",
        "cocreate": "共",
        "commit": "提",
        "contextualise": "脈",
        "coupling": "繋",
        "dialogue": "談",
        "direct": "直",
        "elicit": "引",
        "facilitate": "促",
        "faq": "質",
        "formats": "様",
        "ghost": "幽",
        "ibis": "議",
        "indirect": "間",
        "interactive": "対",
        "log": "誌",
        "loop": "環",
        "merge": "合",
        "ontology": "存",
        "prep": "備",
        "problem": "題",
        "questions": "問",
        "quiz": "試",
        "recipe": "法",
        "reel": "巻",
        "reference": "覧",
        "runbook": "手",
        "scaffold": "足",
        "scorecard": "績",
        "slides": "映",
        "snap": "残",
        "socratic": "導",
        "spike": "査",
        "stage": "幕",
        "story": "話",
        "storyboard": "絵",
        "table": "表",
        "taxonomy": "別",
        "template": "型",
        "test": "験",
        "tight": "簡",
        "timeline": "歴",
        "twin": "双",
        "variants": "変",
        "vet": "評",
        "walkthrough": "歩",
        "wardley": "鎖",
        "wasinawa": "振",
    },
    "method": {
        "abduce": "因",
        "absorb": "冪",
        "actors": "者",
        "adversarial": "攻",
        "align": "調",
        "amorph": "曖",
        "analog": "類",
        "analysis": "析",
        "argue": "論",
        "atomic": "粒",
        "automate": "自",
        "balance": "均",
        "behave": "動",
        "bias": "偏",
        "boom": "極",
        "bound": "限",
        "calc": "計",
        "chain": "繋",
        "cite": "引",
        "clash": "衝",
        "cluster": "集",
        "collapse": "縮",
        "compare": "較",
        "conjoin": "合",
        "control": "掌",
        "converge": "収",
        "crystal": "晶",
        "deduce": "演",
        "depends": "依",
        "diagnose": "診",
        "dimension": "次",
        "domains": "領",
        "drift": "漂",
        "earn": "得",
        "effects": "効",
        "eliminate": "除",
        "enforce": "拘",
        "enter": "入",
        "exhibit": "呈",
        "experimental": "実",
        "falsify": "偽",
        "field": "場",
        "flow": "流",
        "fourfold": "四",
        "gap": "隙",
        "gate": "閘",
        "gloss": "釈",
        "grain": "纹",
        "ground": "地",
        "grove": "蓄",
        "guard": "衛",
        "hollow": "殻",
        "induce": "帰",
        "inversion": "逆",
        "knit": "結",
        "ladder": "階",
        "lateral": "斜",
        "lazy": "遅",
        "mapping": "写",
        "mark": "印",
        "meld": "融",
        "melody": "旋",
        "mesh": "網",
        "migrate": "移",
        "mint": "鋳",
        "mod": "周",
        "models": "型",
        "mu": "無",
        "navigate": "渡",
        "norm": "規",
        "objectivity": "客",
        "operations": "営",
        "orbit": "軌",
        "order": "順",
        "origin": "起",
        "own": "私",
        "paradox": "矛",
        "perturb": "擾",
        "pilot": "先",
        "pin": "留",
        "pinch": "締",
        "polar": "磁",
        "preserve": "守",
        "presume": "決",
        "prioritize": "優",
        "prism": "稜",
        "probability": "確",
        "prune": "削",
        "pulse": "伝",
        "rebase": "換",
        "redact": "消",
        "reify": "形",
        "release": "放",
        "reset": "初",
        "rigor": "厳",
        "ritual": "礼",
        "robust": "堅",
        "root": "準",
        "seep": "溢",
        "sense": "感",
        "sever": "断",
        "shear": "剪",
        "shift": "転",
        "shoshin": "素",
        "simulation": "象",
        "snag": "絡",
        "split": "分",
        "spur": "枝",
        "square": "矩",
        "stumble": "誤",
        "survive": "存",
        "sweep": "探",
        "systemic": "系",
        "thrust": "衡",
        "trace": "跡",
        "unknowns": "未",
        "verify": "証",
        "visual": "絵",
        "winnow": "淘",
        "yield": "任",
    },
    "persona": {
        "audience": {
            "to 5 year old": "童",
            "to CEO": "首",
            "to Kent Beck": "貝",
            "to LLM": "言",
            "to XP enthusiast": "好",
            "to analyst": "析",
            "to designer": "設",
            "to junior engineer": "新",
            "to managers": "監",
            "to platform team": "基",
            "to principal engineer": "長",
            "to product manager": "管",
            "to programmer": "者",
            "to rubber duck": "鴨",
            "to stakeholders": "益",
            "to stream aligned team": "流",
            "to team": "団",
        },
        "intent": {
            "announce": "告",
            "appreciate": "謝",
            "coach": "導",
            "inform": "知",
            "orient": "案",
            "persuade": "説",
            "teach": "教",
        },
        "tone": {
            "casually": "軽",
            "directly": "直",
            "formally": "式",
            "gently": "優",
            "kindly": "慈",
            "wittily": "笑",
        },
        "voice": {
            "as Buddha": "禅",
            "as Kent Beck": "貝",
            "as PM": "監",
            "as Yoda": "逆",
            "as designer": "師",
            "as end user": "用",
            "as enthusiast": "熱",
            "as facilitator": "介",
            "as future historian": "史",
            "as insider": "内",
            "as junior engineer": "駆",
            "as mathematician": "数",
            "as pirate": "海",
            "as plainspeak": "簡",
            "as principal engineer": "纂",
            "as programmer": "程",
            "as prompt engineer": "吟",
            "as scientist": "科",
            "as storyteller": "語",
            "as teacher": "教",
            "as technical writer": "技",
            "as wild": "野",
            "as writer": "著",
        },
    },
    "scope": {
        "act": "為",
        "afford": "構",
        "assume": "仮",
        "authority": "主",
        "cause": "由",
        "cost": "費",
        "cross": "横",
        "dam": "圏",
        "edges": "端",
        "fail": "敗",
        "good": "良",
        "jobs": "需",
        "lacuna": "欠",
        "lag": "遅",
        "lever": "梃",
        "mean": "意",
        "motifs": "紋",
        "must": "必",
        "percept": "覚",
        "product": "商",
        "relations": "縁",
        "stable": "安",
        "storage": "庫",
        "struct": "造",
        "swap": "称",
        "thing": "物",
        "time": "時",
        "view": "視",
    },
    "task": {
        "check": "検",
        "diff": "較",
        "fix": "修",
        "make": "作",
        "pick": "選",
        "plan": "策",
        "probe": "探",
        "pull": "抜",
        "show": "示",
        "sim": "模",
        "sort": "整",
    },
    "topology": {
        "audit": "査",
        "blind": "暗",
        "live": "在",
        "relay": "継",
        "solo": "独",
        "witness": "観",
    },
}

# Category assignments for method tokens (ADR-0144).
# Each method token is assigned to exactly one semantic family by primary use case.
# Tokens that span multiple families are placed by primary use case; contested
# placements are resolved by the authors and recorded here as the authoritative SSOT.
AXIS_KEY_TO_CATEGORY: Dict[str, Dict[str, str]] = {
    "method": {
        "abduce": "Reasoning",
        "absorb": "Diagnostic",
        "actors": "Actor-centered",
        "adversarial": "Diagnostic",
        "align": "Structural",
        "amorph": "Diagnostic",
        "analog": "Generative",
        "analysis": "Structural",
        "argue": "Reasoning",
        "atomic": "Reasoning",
        "automate": "Structural",
        "balance": "Comparative",
        "behave": "Actor-centered",
        "bias": "Reasoning",
        "boom": "Exploration",
        "bound": "Structural",
        "calc": "Reasoning",
        "chain": "Reasoning",
        "cite": "Reasoning",
        "clash": "Diagnostic",
        "cluster": "Structural",
        "collapse": "Structural",
        "compare": "Comparative",
        "conjoin": "Structural",
        "control": "Conduct",
        "converge": "Comparative",
        "crystal": "Structural",
        "deduce": "Reasoning",
        "depends": "Structural",
        "diagnose": "Diagnostic",
        "dimension": "Comparative",
        "domains": "Exploration",
        "drift": "Diagnostic",
        "earn": "Diagnostic",
        "effects": "Temporal/Dynamic",
        "eliminate": "Reasoning",
        "enforce": "Structural",
        "enter": "Structural",
        "experimental": "Exploration",
        "falsify": "Process",
        "field": "Actor-centered",
        "flow": "Temporal/Dynamic",
        "fourfold": "Reasoning",
        "gap": "Structural",
        "gate": "Process",
        "gloss": "Diagnostic",
        "grain": "Diagnostic",
        "ground": "Process",
        "grove": "Generative",
        "guard": "Structural",
        "hollow": "Diagnostic",
        "induce": "Reasoning",
        "inversion": "Diagnostic",
        "knit": "Diagnostic",
        "ladder": "Reasoning",
        "lateral": "Reasoning",
        "lazy": "Conduct",
        "mapping": "Structural",
        "mark": "Temporal/Dynamic",
        "meld": "Comparative",
        "melody": "Diagnostic",
        "mesh": "Diagnostic",
        "migrate": "Structural",
        "mint": "Structural",
        "mod": "Generative",
        "models": "Generative",
        "mu": "Reasoning",
        "navigate": "Exploration",
        "norm": "Diagnostic",
        "objectivity": "Reasoning",
        "operations": "Temporal/Dynamic",
        "orbit": "Temporal/Dynamic",
        "order": "Structural",
        "origin": "Structural",
        "own": "Boundary",
        "paradox": "Reasoning",
        "perturb": "Diagnostic",
        "pilot": "Conduct",
        "pin": "Reasoning",
        "pinch": "Diagnostic",
        "polar": "Comparative",
        "preserve": "Structural",
        "presume": "Conduct",
        "prioritize": "Comparative",
        "prism": "Generative",
        "probability": "Reasoning",
        "prune": "Comparative",
        "pulse": "Temporal/Dynamic",
        "rebase": "Generative",
        "reify": "Generative",
        "release": "Conduct",
        "reset": "Structural",
        "rigor": "Reasoning",
        "ritual": "Conduct",
        "robust": "Diagnostic",
        "root": "Structural",
        "seep": "Diagnostic",
        "sense": "Reasoning",
        "sever": "Structural",
        "shear": "Structural",
        "shift": "Generative",
        "shoshin": "Reasoning",
        "simulation": "Temporal/Dynamic",
        "snag": "Diagnostic",
        "split": "Exploration",
        "spur": "Exploration",
        "square": "Structural",
        "stumble": "Diagnostic",
        "survive": "Diagnostic",
        "sweep": "Exploration",
        "systemic": "Temporal/Dynamic",
        "thrust": "Comparative",
        "trace": "Temporal/Dynamic",
        "unknowns": "Diagnostic",
        "verify": "Reasoning",
        "visual": "Generative",
        "winnow": "Comparative",
        "yield": "Conduct",
    }
}

# Canonical display order for semantic category groups within each axis (ADR-0144).
# Adding a new category requires only updating this dict; all consumers derive order from it.
AXIS_CATEGORY_ORDER: Dict[str, List[str]] = {
    "method": [
        "Process",
        "Reasoning",
        "Exploration",
        "Structural",
        "Diagnostic",
        "Actor-centered",
        "Temporal/Dynamic",
        "Comparative",
        "Generative",
        "Conduct",
    ]
}

# Distilled routing concept phrases for nav surfaces (ADR-0146 Phase 2).
# Each token maps to the shortest phrase that maps a user's framing to that token.
# Tokens sharing the same phrase group into a single routing bullet:
#   e.g. thing + struct → 'Entities/boundaries'
# Covered axes: scope and form only. Method routing uses editorial sub-group
# labels spanning multiple tokens and stays hardcoded until a future ADR.
AXIS_KEY_TO_ROUTING_CONCEPT: Dict[str, Dict[str, str]] = {
    "channel": {
        "adr": "Architecture decision record",
        "agent": "Agent definition output",
        "aloud": "Deliver via system TTS",
        "browse": "Drive a browser via agent-browser CLI",
        "canvas": "Canvas rendering skill output",
        "code": "Code output",
        "codetour": "VS Code tour",
        "demo": "Pull request evidence artifact",
        "diagram": "Mermaid diagram",
        "draw": "ASCII spatial layout",
        "formal": "Formal notation specification",
        "gherkin": "Gherkin scenarios",
        "github": "Deliver via gh CLI to GitHub",
        "html": "HTML output",
        "hunk": "Deliver via Hunk diff review session",
        "image": "Image output",
        "jira": "Jira formatting",
        "ledger": "Persistent categorized ledger",
        "notebook": "Jupyter notebook",
        "notion": "Deliver to Notion via ntn CLI",
        "plain": "Plain prose",
        "presenterm": "Slide deck",
        "remote": "Remote delivery",
        "shellscript": "Shell script",
        "sketch": "D2 diagram",
        "skill": "Agent skill definition",
        "slack": "Slack formatting",
        "store": "Persist to durable storage",
        "svg": "SVG output",
        "sync": "Session plan",
        "video": "Video output",
        "zettel": "Zettelkasten capture",
    },
    "completeness": {
        "deep": "Unpack reasoning layers and fine details",
        "descend": "One part at a time, each to completion",
        "fixpoint": "Repeat to a stable fixed point",
        "full": "Every named element, one level deep — no sub-elements",
        "gist": "Essential points only",
        "grow": "Expand on demand",
        "max": "Exhaustive — every case, every edge",
        "minimal": "Briefest valid response",
        "mirror": "Reference's classes plus subject extras",
        "narrow": "Focused depth on a specific slice",
        "prime": "Highest-leverage concepts first, stop at functional grounding",
        "ration": "Allocate coverage depth by a named situational score",
        "skim": "Surface-level coverage",
        "zoom": "Full-range coverage at adaptive granularity",
    },
    "directional": {
        "bog": "Reflect + act",
        "dig": "Concrete/specific",
        "dip bog": "Concrete, structural, and acting",
        "dip ong": "Concrete and acting",
        "dip rog": "Concrete, structural, and reflective",
        "fig": "Abstract + concrete",
        "fip bog": "All four compass directions",
        "fip ong": "Full vertical and acting",
        "fip rog": "Full vertical, structural, and reflective",
        "fly bog": "Abstract, structural, and acting",
        "fly ong": "Abstract and acting",
        "fly rog": "Abstract, structural, and reflective",
        "fog": "Abstractify/generalise",
        "jog": "No compass push",
        "ong": "Act and extend",
        "rog": "Reflect on structure",
    },
    "form": {
        "actions": "Actionable next steps",
        "activities": "Session activities",
        "axiom": "Named constraints ruling out interpretations",
        "bullets": "Bullet points",
        "cards": "Cards/items",
        "case": "Decision documentation",
        "chart": "Data visualization",
        "checklist": "Actionable next steps",
        "cocreate": "Collaborative process",
        "commit": "Commit message",
        "contextualise": "LLM context package",
        "coupling": "Coupling map",
        "dialogue": "Dialogue between identified speakers",
        "direct": "Lead with conclusion",
        "elicit": "Elicitation instrument",
        "facilitate": "Facilitation plan",
        "faq": "FAQ format",
        "formats": "Format comparison",
        "ghost": "Workflow execution trace",
        "ibis": "Deliberation map",
        "indirect": "Background then conclusion",
        "interactive": "Multi-turn exchange",
        "log": "Work log entry",
        "loop": "Signed causal loop map",
        "merge": "Combine sources",
        "ontology": "Domain concept and relation map",
        "prep": "Experiment design",
        "problem": "Problem statements",
        "questions": "Probing questions",
        "quiz": "Quiz structure",
        "recipe": "Step-by-step with custom notation",
        "reel": "Animated scene sequence specification",
        "reference": "Retrieval-oriented lookup",
        "runbook": "Procedure for an operator to perform",
        "scaffold": "Building understanding",
        "scorecard": "KPI metrics with targets and status",
        "slides": "Presentation slide deck",
        "snap": "State snapshot for resumption",
        "socratic": "Question-led inquiry",
        "spike": "Research spike",
        "stage": "Named-state sequence with explicit transition artifacts",
        "story": "User story",
        "storyboard": "Numbered panels with Scene and Narration",
        "table": "Structured comparison",
        "taxonomy": "Classification system",
        "template": "Fill-in-the-blank artifact",
        "test": "Test cases",
        "tight": "Concise prose",
        "timeline": "Timeline or sequence layout",
        "twin": "Side-by-side comparison",
        "variants": "Multiple alternatives",
        "vet": "Post-experiment review",
        "walkthrough": "Linear step-by-step narration",
        "wardley": "Wardley map",
        "wasinawa": "What/So What/Now What",
    },
    "method": {
        "abduce": "Best explanation",
        "absorb": "Repeat-safe by design",
        "actors": "People/roles",
        "adversarial": "Stress test",
        "align": "Restore structural coherence",
        "amorph": "Fluid/amorphous structure",
        "analog": "Reasoning by analogy",
        "analysis": "Decompose components",
        "argue": "Formal argument",
        "atomic": "One observable change per step",
        "automate": "Automate repeatable steps",
        "balance": "Equilibrium description",
        "behave": "Behavioral gap analysis and minimal intervention",
        "bias": "Cognitive biases",
        "boom": "Extreme scale behavior",
        "bound": "Contain side effects",
        "calc": "Formal calculation",
        "chain": "Each step cites predecessor's actual output",
        "cite": "Evidence/sources",
        "clash": "Structural conflicts",
        "cluster": "Group/categorize",
        "collapse": "Minimize to canonical form",
        "compare": "Side-by-side comparison",
        "conjoin": "Joint conditions / all required together",
        "control": "Focus on what you control",
        "converge": "Narrow to recommendation",
        "crystal": "Crystallize into explicit structure",
        "deduce": "Logical deduction",
        "depends": "Dependency tracing",
        "diagnose": "Root cause",
        "dimension": "Multiple dimensions",
        "domains": "Bounded contexts",
        "drift": "Underenforced conclusions",
        "earn": "Differences from a reference",
        "effects": "Second-order effects",
        "eliminate": "Rule out rivals by defeater",
        "enforce": "Convert procedural to structural dependencies",
        "enter": "Step into a frame or perspective",
        "exhibit": "Literal outcomes, open gaps",
        "experimental": "Design experiments",
        "falsify": "Attributable failing and passing observations",
        "field": "Structural field effects",
        "flow": "Step-by-step flow",
        "fourfold": "Exhaust stance space",
        "gap": "Implicit gaps",
        "gate": "Hard-blocking checkpoint — next action blocked until condition is objectively met",
        "gloss": "Compress unfamiliar system for external intervention; name losses",
        "grain": "Latent structural direction / real vs illusory optionality",
        "ground": "Establish correctness through evidence",
        "grove": "Compounding effects",
        "guard": "Fail early at the boundary",
        "hollow": "Identify structural escape routes in prompts",
        "induce": "Generalise from examples",
        "inversion": "Start from failure",
        "knit": "Internal belonging",
        "ladder": "Abstraction level traversal",
        "lateral": "Resist obvious framing; seek non-obvious angle",
        "lazy": "Resolve choices just in time",
        "mapping": "Spatial map",
        "mark": "Audit trail",
        "meld": "Combinations/overlaps",
        "melody": "Seam pressure profile",
        "mesh": "Coupling analysis",
        "migrate": "Compatibility transition path",
        "mint": "Constructive derivation",
        "mod": "Cyclic/periodic patterns",
        "models": "Named mental models",
        "mu": "Irresolvable conjunction; no elaboration",
        "navigate": "Where am I / what's next / available moves",
        "norm": "Departures from established practice",
        "objectivity": "Facts vs opinions",
        "operations": "Objective, constraints, and tradeoffs",
        "orbit": "Attractor geometry",
        "order": "Abstract ordering",
        "origin": "Historical causation",
        "own": "Operator-private scope",
        "paradox": "Unresolved generative tension",
        "perturb": "Introduce controlled variations",
        "pilot": "Order by learning rate",
        "pin": "Claims tied to recorded observations",
        "pinch": "Margin per constraint; the binding one",
        "polar": "Pursuit/avoidance",
        "preserve": "Backward compatibility",
        "presume": "Proceed without approval",
        "prioritize": "Rank by importance",
        "prism": "Enumerate frames then apply each",
        "probability": "Statistical reasoning",
        "prune": "Presume removable; keep what uniquely serves",
        "pulse": "Content/medium separation and the medium's effect on delivery",
        "rebase": "Alternative basis re-expression",
        "redact": "Criteria-governed content removal for general audience",
        "reify": "Make implicit explicit",
        "release": "De-weight transient features",
        "reset": "Clean slate/greenfield",
        "rigor": "Disciplined reasoning",
        "ritual": "Structure via established roles and procedures",
        "robust": "Works across futures",
        "root": "Single source of truth",
        "seep": "Scope overreach",
        "sense": "Weighted impression before analysis",
        "sever": "Enforce domain separation",
        "shear": "Coupling mitigation",
        "shift": "Rotate perspectives",
        "shoshin": "Deliberate frame selection — admit/exclude/carry frames, reason under the selection, reconcile; dynamically partition reasoning by choosing which frames govern a pass "
        "(beginner's mind = exclude all inherited frames)",
        "simulation": "Scenario walkthrough",
        "snag": "Coupling detection",
        "split": "Decompose in isolation",
        "spur": "Multiple paths",
        "square": "Semantic opposition map",
        "stumble": "Reader stumbles",
        "survive": "Environmental arbitration",
        "sweep": "Enumerate option space",
        "systemic": "System as whole",
        "thrust": "Catalog structural forces",
        "trace": "Sequential narration",
        "unknowns": "Unknown unknowns",
        "verify": "Falsification pressure",
        "visual": "Perceptual encoding",
        "winnow": "Resize candidates, then keep the greatest decision-value per unit total cost",
        "yield": "Minimal intervention / natural resolution",
    },
    "scope": {
        "act": "Actions/tasks",
        "afford": "Available action space",
        "assume": "Premises/preconditions",
        "authority": "Actors with authority",
        "cause": "Causes, effects, mechanisms",
        "cost": "Resources spent and tradeoffs",
        "cross": "Cross-cutting concerns",
        "dam": "Containment and boundaries",
        "edges": "Entry, exit, and handoff",
        "fail": "Failure modes",
        "good": "Quality/criteria",
        "jobs": "User outcomes and adoption pressures",
        "lacuna": "Implied absences",
        "lag": "Feedback latency",
        "lever": "Intervention/leverage points",
        "mean": "Understanding/meaning",
        "motifs": "Recurring patterns",
        "must": "What must always hold",
        "percept": "Perceptual presentation",
        "product": "Audience and value exchange",
        "relations": "Connections / relationships between things",
        "stable": "Self-maintaining, persistent states",
        "storage": "Durable state and storage layer",
        "struct": "Entities/boundaries",
        "swap": "Symmetry and where it breaks",
        "thing": "Entities/boundaries",
        "time": "Sequences/change",
        "view": "Perspectives",
    },
    "task": {
        "check": "Evaluate pass/fail",
        "diff": "Compare subjects",
        "fix": "Reformat/edit",
        "make": "Create new content",
        "pick": "Choose from options",
        "plan": "Propose strategy",
        "probe": "Analyse/surface structure",
        "pull": "Extract/select subset",
        "show": "Explain/describe",
        "sim": "Play out scenario",
        "sort": "Arrange/categorize",
    },
    "topology": {
        "audit": "Locally defensible claims, adversarial scrutiny",
        "blind": "Reconstruct context for future replay",
        "live": "Live inner state, per-segment externalization",
        "relay": "Handoff-ready, continuation-safe reasoning",
        "solo": "Unobserved reasoning",
        "witness": "Surface assumptions for continuous observer",
    },
}

# ADR-0147: Cross-axis composition semantics.
# Structure: axis_a → token_a → axis_b → {"natural": [...], "cautionary": {token: warning}}
#
# "natural": token_b combinations that work with token_a without any special
#            interpretation. The LLM produces good output without explicit guidance.
#            Positive "what does this produce" cases are handled by the universal
#            channel-wins-reframe rule in the Reference Key (metaPromptConfig.py).
#
# "cautionary": token_b combinations that tend to produce poor output for structural
#               reasons the universal rule cannot predict. Only non-derivable entries
#               belong here. Format: "tends to X because Y; prefer Z instead".
#               No combination is blocked — these are guidance, not restrictions.
#
# Axis-level descriptions for empty-state UI panels (SPA + TUI2).
# Shown when no token is selected on an axis tab/section so users understand
# what the axis means, when to use it, and what skipping it means.
AXIS_KEY_TO_AXIS_DESC: Dict[str, str] = {
    "audience": "Who this is for — shapes vocabulary, depth, and framing.",
    "channel": "Delivery format — the artifact type or platform the response targets (diagram, script, slides, HTML, image/video, etc.).",
    "completeness": "Depth of coverage — from a quick pass to exhaustive treatment.",
    "directional": "Compass modifier shaping how the response is oriented, applied on top of task, scope, and method. Distinct from scope (which selects what dimension of the topic to focus on) and "
    "method (which selects the reasoning approach). Use to push the response angle: abstract↑ concrete↓ reflect← act→. jog is the null directional (no push). Compound tokens span the "
    "spectrum in their combined directions simultaneously — not alternating or sequential. fig (fog + dig) spans the full vertical range; bog (rog + ong) spans the full horizontal range. "
    "Three prefix families encode vertical orientation: fly prefix = fog (abstract); dip prefix = dig (concrete); fip prefix = fig (full vertical span, abstract + concrete). The second "
    "component (rog, ong, bog) adds horizontal orientation independently — so fly-rog = abstract + structural/reflective; dip-ong = concrete + acting; fip-bog = all four directions. A "
    "directional changes the angle from which the subject is treated, never the facts about it: it introduces no detail about the subject that the subject or input does not supply, "
    "except where that detail is presented as an illustration rather than as part of the subject.",
    "form": "Output structure — how the response is organised (bullets, table, recipe, story, map, etc.). When a form and a channel are both active, the channel defines the output format and the form "
    "describes the conceptual organisation within that format. Where the channel has a construct that can carry the form, the form is expressed through that construct rather than as prose "
    "alongside the artifact; where it has none, the form's content goes in a block adjacent to the artifact. A composition rule for the specific pair governs over this default.",
    "intent": "The purpose of the response — the motivation the speaker has.",
    "method": "Reasoning approach — how to think through the problem. Up to five can be combined. A method governs planning and intermediate steps, not only the final output. A method's steps are "
    "carried out, not replaced by a summary, paraphrase, or key principles derived from them. How much a method step is compressed is set by the completeness token, never by how obvious the "
    "conclusion seems. Where a method has the response record that a step is complete, that record stands in for the step only when the evidence it relies on appears in the transcript.",
    "persona": "Communication style — who speaks, for whom, and in what tone.",
    "persona_preset": "A bundled preset combining voice, audience, and tone in one choice.",
    "scope": "Which dimension of the topic to focus on (entities, structure, meaning, actions, quality). Up to three.",
    "task": "What the response does — the primary action to perform.",
    "tone": "The emotional register — how the response sounds.",
    "topology": "Who the reasoning is externalised for, and what must therefore be visible in the output — a future reader reconstructing it, a live observer checking each transition, a challenger "
    "testing each claim, or no observer at all. Each token names text the response must carry before the conclusions that depend on it. When a channel is also active, where the channel has "
    "a construct that can carry that text — comments in code, step narration in a tour, descriptive fields in a specification — it is expressed through that construct rather than as prose "
    "beside the artifact; where it has none, the text goes in a block adjacent to the artifact. A channel that produces a specification is itself text and can carry it. Where a completeness "
    "token caps depth absolutely, the required text compresses to its shortest labelled form rather than being dropped — the label and the reference from each conclusion to it survive, and "
    "only the elaboration is suppressed. A composition rule for the specific pair governs over this default.",
    "voice": "Who is speaking — the perspective and expertise level.",
}

AXIS_KEY_TO_AXIS_HEURISTICS: Dict[str, List[str]] = {
    "audience": [
        "for whom",
        "intended audience",
        "reader level",
        "target reader",
        "who is reading",
        "who should understand",
    ],
    "channel": [
        "artifact type",
        "delivery format",
        "generate a",
        "output channel",
        "output type",
        "produce a",
        "what artifact",
    ],
    "completeness": [
        "depth of coverage",
        "detail level",
        "exhaustiveness",
        "how complete",
        "how much detail",
        "how thorough",
        "level of depth",
    ],
    "directional": [
        "direction of response",
        "emphasis direction",
        "lean abstract",
        "lean concrete",
        "lean more",
        "push toward",
        "response bias",
        "tilt toward",
    ],
    "form": [
        "format the response",
        "how to structure",
        "output format",
        "output structure",
        "present as",
        "response shape",
        "structure as",
    ],
    "intent": [
        "aim of output",
        "communication intent",
        "goal of communication",
        "purpose of response",
        "response goal",
        "what to accomplish",
    ],
    "method": [
        "analysis method",
        "cognitive strategy",
        "how to approach",
        "how to reason",
        "how to think",
        "reasoning approach",
        "thinking style",
    ],
    "scope": [
        "breadth of coverage",
        "coverage area",
        "focus on",
        "how much to include",
        "scope of response",
        "what to cover",
        "what to include",
    ],
    "tone": [
        "attitude of response",
        "emotional tone",
        "formality level",
        "how formal",
        "register",
        "sentiment",
        "tone of voice",
    ],
    "topology": [
        "epistemic stance",
        "how to observe",
        "observation mode",
        "observer role",
        "perspective mode",
        "witness mode",
    ],
    "voice": [
        "communication style",
        "how to communicate",
        "how to write",
        "register",
        "voice style",
        "writing voice",
    ],
}

CROSS_AXIS_COMPOSITION: Dict[str, Dict[str, Dict[str, Any]]] = {
    "channel": {
        "shellscript": {
            "task": {
                "natural": ["make", "fix", "show", "pulse", "pull"],
                "cautionary": {
                    "sim": "tends to produce thin output — simulation is inherently narrative, not executable; consider remote or no channel instead",
                    "probe": "tends to miss analytical depth — a prose channel provides richer analysis; valid only for narrow system-probe scripts",
                },
            },
            "audience": {
                "natural": [
                    "to-programmer",
                    "to-principal-engineer",
                    "to-junior-engineer",
                    "to-platform-team",
                    "to-llm",
                ],
                "cautionary": {
                    "to-ceo": "tends to be inaccessible to a non-technical audience; consider plain or presenterm instead",
                    "to-managers": "tends to be inaccessible to a non-technical audience; consider plain or sync instead",
                    "to-stakeholders": "tends to be inaccessible to a non-technical audience; consider plain or presenterm instead",
                    "to-team": "accessible only to technical members of a mixed audience; consider plain instead",
                },
            },
        },
        "code": {
            "task": {
                "natural": ["make", "fix", "show", "pulse", "pull", "check"],
                "cautionary": {
                    "sim": "tends to produce thin placeholder code — simulation is narrative, not executable; consider remote or no channel instead",
                    "probe": "tends to miss analytical depth — a prose channel provides richer analysis; valid only for narrow introspection scripts",
                },
            },
            "audience": {
                "natural": [
                    "to-programmer",
                    "to-principal-engineer",
                    "to-junior-engineer",
                    "to-platform-team",
                    "to-llm",
                ],
                "cautionary": {
                    "to-ceo": "inaccessible to a non-technical audience; use plain or presenterm instead",
                    "to-managers": "inaccessible to a non-technical audience; use plain instead",
                    "to-stakeholders": "inaccessible to a non-technical audience; use plain or presenterm instead",
                    "to-team": "accessible only to technical members of a mixed audience",
                },
            },
        },
        "formal": {
            "task": {"natural": ["probe", "make", "ground"]},
            "audience": {
                "natural": [
                    "to-programmer",
                    "to-principal-engineer",
                    "to-platform-team",
                    "to-llm",
                ],
                "cautionary": {
                    "to-ceo": "formal notation is highly technical; inaccessible to non-technical audiences; use plain or presenterm instead",
                    "to-managers": "formal notation requires technical expertise; use plain instead",
                    "to-stakeholders": "formal notation is technical specification; use plain or presenterm instead",
                    "to-team": "accessible only to technical members; consider plain for mixed audiences",
                    "to-junior-engineer": "formal notation may be too abstract without context; consider plain with examples",
                },
            },
        },
        "gherkin": {
            "task": {"natural": ["make", "check"]},
            "completeness": {
                "natural": ["full", "minimal"],
                "cautionary": {
                    "skim": "tends to produce incomplete scenarios — Gherkin steps need concrete action/assertion detail to be executable; use full or minimal "
                    "instead"
                },
            },
            "form": {
                "natural": ["story"],
                "cautionary": {
                    "recipe": "recipe defines a custom notation and a key for reading it; Gherkin's fixed Given/When/Then vocabulary cannot introduce a new notation or "
                    "its key; use plain or code"
                },
            },
        },
        "adr": {
            "task": {
                "natural": ["plan", "probe", "make", "pick"],
                "cautionary": {
                    "sim": "tends to be incoherent — scenario playback is narrative; ADR is a decision artifact with no room for simulation output"
                },
            },
            "completeness": {
                "natural": ["full", "deep"],
                "cautionary": {
                    "skim": "tends to produce incomplete decisions — ADRs need full context and consequences to be actionable; use full or deep instead"
                },
            },
        },
        "ledger": {
            "task": {"natural": ["pick", "plan", "diff", "make", "check"]},
            "topology": {
                "cautionary": {
                    "witness": "ledger emits only content under Facts, Decisions, Constraints and Open Questions, and excludes reasoning traces by design — that "
                    "exclusion is what distinguishes it from store. witness requires each assumption and its epistemic basis to be named before the "
                    "conclusion that depends on it, which is the trace ledger discards, and ledger replaces conversational output rather than adding to it, "
                    "so there is nowhere else for the trace to go. Use store, which is additive: the trace reaches the reader and the durable content is "
                    "still persisted",
                    "audit": "ledger emits only content under Facts, Decisions, Constraints and Open Questions, and excludes reasoning traces by design — that "
                    "exclusion is what distinguishes it from store. audit requires each premise to be named before the conclusion that rests on it, which is "
                    "the trace ledger discards, and ledger replaces conversational output rather than adding to it, so there is nowhere else for the trace to "
                    "go. Use store, which is additive: the challenge per claim reaches the reader and the durable content is still persisted",
                }
            },
            "form": {
                "cautionary": {
                    "case": "ledger emits only content under Facts, Decisions, Constraints and Open Questions, and excludes reasoning traces by design — that exclusion is "
                    "what distinguishes it from store. case builds background, evidence, trade-offs and alternatives before converging on a recommendation, and "
                    "everything before the convergence is the trace ledger discards; a ledger entry records the settled decision, not the argument that reached "
                    "it. Use store to keep both, or drop the channel when the argument is the deliverable",
                    "indirect": "ledger emits only content under Facts, Decisions, Constraints and Open Questions, and excludes reasoning traces by design — that "
                    "exclusion is what distinguishes it from store. indirect leads with background, reasoning and trade-offs and arrives at the bottom line "
                    "last, so the part ledger keeps is the part indirect defers; the ordering indirect exists to impose is not observable in a categorized "
                    "record. Use store to keep both, or drop the channel",
                }
            },
        },
        "aloud": {
            "task": {"natural": ["show", "pull"]},
            "completeness": {
                "cautionary": {
                    "max": "spoken delivery condenses to speech density and summarizes rather than truncates; max treats omissions as errors, which a spoken "
                    "response cannot satisfy; use gist or minimal instead",
                    "full": "spoken delivery condenses to speech density; full coverage of every named element exceeds a natural spoken length; use gist or minimal "
                    "instead",
                }
            },
            "form": {
                "cautionary": {
                    "table": "a table encodes meaning in the position of a cell within its row and column, and speech has no positional dimension to carry that; aloud also "
                    "strips long enumerations before speaking, so the rows are condensed away. Unlike a written channel there is no adjacent block to place the "
                    "grid in. Use bullets or reference for a spoken comparison, or drop aloud to keep the grid",
                    "twin": "twin gives each alternative equal structural weight by placing them side by side, and speech is strictly sequential, so whichever alternative "
                    "is spoken second is heard as the later one rather than the equal one. Unlike a written channel there is no adjacent block to place the columns "
                    "in. Use bullets or reference for a spoken comparison, or drop aloud to keep the parallel structure",
                }
            },
        },
        "hunk": {"task": {"natural": ["check", "fix", "diff"]}},
        "draw": {"task": {"natural": ["sort", "diff", "show"]}},
        "svg": {"task": {"natural": ["make", "show"]}},
        "canvas": {"task": {"natural": ["show", "sort", "diff", "plan"]}},
        "diagram": {
            "task": {
                "natural": ["show", "sort", "plan", "diff"],
                "cautionary": {
                    "sim": "a scenario unfolding over time is narrative — diagram syntax renders structure and sequence, not an account of what happens as conditions "
                    "change; use no channel"
                },
            }
        },
        "demo": {
            "task": {
                "natural": ["check", "fix", "make"],
                "cautionary": {
                    "probe": "the evidence artifact is an action paired with the result as it appeared; an analysis is neither an action nor a captured result, so there is "
                    "nothing to evidence; use no channel",
                    "show": "the evidence artifact is an action paired with the result as it appeared; an explanation is neither an action nor a captured result; use no "
                    "channel",
                },
            }
        },
        "agent": {
            "task": {
                "natural": ["make"],
                "cautionary": {
                    "check": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would evaluate the subject rather than the verdict they asked for; use no channel when the verdict is the deliverable",
                    "diff": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would compare the subjects rather than the comparison they asked for; use no channel when the comparison is the deliverable",
                    "probe": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would analyze the subject rather than the analysis they asked for; use no channel when the analysis is the deliverable",
                    "show": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would explain the subject rather than the explanation they asked for; use no channel when the explanation is the deliverable",
                },
            }
        },
        "skill": {
            "task": {
                "natural": ["make"],
                "cautionary": {
                    "check": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would evaluate the subject rather than the verdict they asked for; use no channel when the verdict is the deliverable",
                    "diff": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would compare the subjects rather than the comparison they asked for; use no channel when the comparison is the deliverable",
                    "probe": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would analyze the subject rather than the analysis they asked for; use no channel when the analysis is the deliverable",
                    "show": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would explain the subject rather than the explanation they asked for; use no channel when the explanation is the deliverable",
                },
            }
        },
        "image": {
            "task": {
                "natural": ["make"],
                "cautionary": {
                    "check": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would evaluate the subject rather than the verdict they asked for; use no channel when the verdict is the deliverable",
                    "diff": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would compare the subjects rather than the comparison they asked for; use no channel when the comparison is the deliverable",
                    "fix": "fix succeeds only if meaning is preserved, and an image cannot be compared against the source to check that; the transformed content the task "
                    "asks for is not produced; use no channel",
                    "probe": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would analyze the subject rather than the analysis they asked for; use no channel when the analysis is the deliverable",
                    "pull": "pull extracts a subset of the source without altering it; an image is a new artifact rather than the extracted material, so the subset is not "
                    "delivered; use no channel",
                    "show": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would explain the subject rather than the explanation they asked for; use no channel when the explanation is the deliverable",
                },
            }
        },
        "video": {
            "task": {
                "natural": ["make"],
                "cautionary": {
                    "check": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would evaluate the subject rather than the verdict they asked for; use no channel when the verdict is the deliverable",
                    "diff": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would compare the subjects rather than the comparison they asked for; use no channel when the comparison is the deliverable",
                    "fix": "fix succeeds only if meaning is preserved, and a video cannot be compared against the source to check that; the transformed content the task "
                    "asks for is not produced; use no channel",
                    "probe": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would analyze the subject rather than the analysis they asked for; use no channel when the analysis is the deliverable",
                    "pull": "pull extracts a subset of the source without altering it; a video is a new artifact rather than the extracted material, so the subset is not "
                    "delivered; use no channel",
                    "show": "a constructor channel produces a specification for a tool or artifact, not the task's own output; the reader receives a spec for something "
                    "that would explain the subject rather than the explanation they asked for; use no channel when the explanation is the deliverable",
                },
            }
        },
        "browse": {"task": {"natural": ["make", "check", "pull"]}},
        "zettel": {
            "task": {
                "natural": ["pull", "probe", "show"],
                "cautionary": {
                    "make": "a note captures a claim about something that already holds; a newly created artifact is the thing itself rather than a claim about it, so "
                    "there is nothing to state as a one-claim note until the artifact exists and something is asserted about it; use no channel",
                    "fix": "a note captures a claim; a reformatted artifact is the transformed content itself rather than a claim about it, and capturing it as notes "
                    "discards the transformation the task asks for; use no channel",
                },
            }
        },
        "github": {
            "task": {
                "natural": ["make", "fix", "check", "diff"],
                "cautionary": {
                    "sim": "a scenario played out over time has no natural GitHub artifact — an issue, comment, or pull request records a state or a change, not an "
                    "unfolding sequence; use no channel"
                },
            }
        },
        "notion": {"task": {"natural": ["make", "show", "pull", "check", "pick"]}},
        "notebook": {
            "task": {"natural": ["make", "show", "probe", "sim"]},
            "form": {"natural": ["scorecard"]},
        },
        "codetour": {
            "task": {
                "natural": ["make", "fix", "show", "pull"],
                "cautionary": {
                    "sim": "tends to be incoherent — simulation is narrative with no code subject to navigate"
                },
            },
            "audience": {
                "natural": [
                    "to-programmer",
                    "to-principal-engineer",
                    "to-junior-engineer",
                    "to-platform-team",
                    "to-llm",
                ],
                "cautionary": {
                    "to-ceo": "codetour produces a VS Code JSON file — inaccessible to non-technical audiences; use plain or presenterm instead",
                    "to-managers": "codetour produces a VS Code JSON file — inaccessible to non-technical audiences; use plain instead",
                    "to-stakeholders": "codetour produces a VS Code JSON file — inaccessible to non-technical audiences; use plain or presenterm instead",
                    "to-team": "accessible only to technical members of a mixed audience; consider plain instead",
                },
            },
        },
        "sketch": {
            "task": {"natural": ["make", "plan", "show", "probe"]},
            "form": {"cautionary": {}},
        },
        "sync": {
            "task": {
                "natural": ["plan", "make", "show"],
                "cautionary": {
                    "sim": "tends to be unfocused — scenario playback is narrative and doesn't produce a structured session agenda; use plan or make instead",
                    "probe": "tends to miss the purpose — analytical probing doesn't translate into actionable session steps; use plan or show instead",
                },
            },
            "completeness": {
                "natural": ["full", "minimal", "gist"],
                "cautionary": {
                    "max": "tends to be unusable — session plans require practical brevity; max treats omissions as errors and produces overloaded agendas; use full "
                    "or minimal instead"
                },
            },
        },
        "html": {
            "task": {
                "natural": ["make", "fix", "show", "pulse", "pull", "check"],
                "cautionary": {
                    "sim": "tends to produce placeholder markup — simulation is narrative, not executable; consider remote or no channel instead",
                    "probe": "tends to miss analytical depth — valid only for narrow introspection scripts; a prose channel provides richer analysis",
                },
            }
        },
        "presenterm": {
            "task": {
                "natural": ["make", "show", "plan", "pull"],
                "cautionary": {
                    "fix": "tends to be too granular — code fixes don't translate into slide content; use make or show instead",
                    "probe": "tends to miss depth — analytical probing is hard to condense into slides; use show or plan instead",
                },
            },
            "completeness": {
                "natural": ["minimal", "gist"],
                "cautionary": {
                    "max": "tends to be undeliverable — slides require brevity; max produces overloaded decks; use minimal or gist instead",
                    "deep": "same constraint as max — slide format cannot accommodate deep analysis; use minimal or gist instead",
                    "zoom": "zoom requires both ends of the magnitude range as explicit anchors and substantive coverage per exponentially-spaced bucket, so "
                    "bucket count is set by the subject's span rather than any budget; a twelve-slide deck cannot absorb it; use minimal or gist "
                    "instead",
                },
            },
        },
    },
    "form": {
        "problem": {
            "task": {
                "natural": ["probe", "make", "show"],
                "cautionary": {
                    "fix": "fix is a reformat task in bar's grammar, not a repair task — a problem statement's current and desired states describe a gap rather than "
                    "transforming the given content; use probe when the cause of the gap is what the response investigates"
                },
            },
            "channel": {
                "cautionary": {
                    "sync": "a problem statement is a static artifact, not a live session agenda; use no channel when the report is the deliverable"
                }
            },
        },
        "commit": {
            "completeness": {
                "natural": ["gist", "minimal"],
                "cautionary": {
                    "max": "tends to produce truncated or overloaded messages — commit format has no room for depth; use gist or minimal instead"
                },
            },
            "directional": {
                "cautionary": {
                    "fig": "commit message has no room for full vertical (abstract+concrete) range; use gist or minimal completeness",
                    "bog": "commit message has no room for full horizontal (reflective+acting) range; use gist or minimal completeness",
                    "fly-ong": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fly-rog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fly-bog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fip-ong": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fip-rog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fip-bog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "dip-ong": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "dip-rog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "dip-bog": "compound directional requires multi-dimensional depth commit format cannot accommodate; use gist or minimal",
                    "fog": "fog requires multi-dimensional breadth commit format cannot accommodate; use gist or minimal",
                },
                "cautionary_notes": {
                    "fig": "Conflict: commit format constrains range — format governs over directional.",
                    "bog": "Conflict: commit format constrains range — format governs over directional.",
                    "fly-ong": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fly-rog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fly-bog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fip-ong": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fip-rog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fip-bog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "dip-ong": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "dip-rog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "dip-bog": "Conflict: commit format cannot accommodate compound directional depth — format governs.",
                    "fog": "Conflict: commit format constrains breadth — format governs over directional.",
                },
            },
        },
        "case": {"channel": {"natural": ["plain", "slack", "jira", "sync"]}},
        "contextualise": {"channel": {"natural": ["plain", "sync", "jira", "slack"]}},
        "faq": {"channel": {"natural": ["plain", "slack", "jira"], "cautionary": {}}},
        "log": {
            "channel": {"natural": ["plain", "jira", "slack", "sync"], "cautionary": {}}
        },
        "coupling": {
            "channel": {"natural": ["diagram", "sketch", "svg"]},
            "method": {"natural": ["snag", "mesh"]},
        },
        "timeline": {
            "channel": {"natural": ["diagram", "sketch", "svg"]},
            "method": {"natural": ["trace", "flow"]},
        },
        "questions": {
            "channel": {"natural": ["plain", "slack", "diagram"], "cautionary": {}}
        },
        "recipe": {
            "channel": {
                "natural": ["plain", "slack", "code", "shellscript"],
                "cautionary": {
                    "svg": "recipe defines a custom notation and a key for reading it; SVG renders marks, not a legible notation key readers can apply; use plain or code",
                    "presenterm": "recipe's notation and its key need to be read together; slide sections separate them across slides, so the key is not in view where the "
                    "notation is used; use plain or sync instead",
                },
            }
        },
        "template": {
            "channel": {
                "natural": ["plain", "slack", "html"],
                "cautionary": {
                    "shellscript": "template IS the whole response — every position that varies between uses is an empty labeled slot, so it cannot sit alongside an "
                    "executable script rather than replacing it; use plain or no channel",
                    "gherkin": "template slots cannot be expressed as Given/When/Then assertions; use plain or no channel",
                },
            }
        },
        "socratic": {
            "channel": {
                "natural": ["plain", "slack"],
                "cautionary": {
                    "shellscript": "socratic must name a claim from the user's input before questioning it; an output-only script contains no user position to examine, "
                    "so the subject socratic operates on is absent rather than merely unrenderable; use plain or no channel",
                    "codetour": "socratic must name a claim from the user's input before questioning it; a tour of existing code contains no user position to examine, "
                    "so the subject socratic operates on is absent rather than merely unrenderable; use plain or no channel",
                    "browse": "socratic must name a claim from the user's input before questioning it; a response that drives an external target contains no user "
                    "position to examine, so the subject socratic operates on is absent rather than merely unrenderable; use plain or no channel",
                },
            }
        },
        "spike": {
            "channel": {
                "natural": ["plain", "slack", "jira"],
                "cautionary": {
                    "gherkin": "spike is open-ended exploration; Gherkin requires concrete Given/When/Then structure incompatible with spike's question framing; use "
                    "plain"
                },
            }
        },
    },
    "completeness": {
        "gist": {
            "directional": {
                "cautionary": {
                    "fig": "gist cannot express full vertical (abstract+concrete) range simultaneously; use full or deep instead",
                    "bog": "gist cannot express full horizontal (reflective+acting) range simultaneously; use full or deep instead",
                    "fly-ong": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "fly-rog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "fly-bog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "fip-ong": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "fip-rog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "fip-bog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "dip-ong": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "dip-rog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                    "dip-bog": "compound directional requires multi-dimensional depth gist cannot accommodate; use full or deep instead",
                },
                "cautionary_notes": {
                    "fig": "Conflict: gist brevity limits directional range — completeness governs.",
                    "bog": "Conflict: gist brevity limits directional range — completeness governs.",
                    "fly-ong": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "fly-rog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "fly-bog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "fip-ong": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "fip-rog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "fip-bog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "dip-ong": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "dip-rog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                    "dip-bog": "Conflict: gist brevity limits compound directional depth — completeness governs.",
                },
            }
        },
        "skim": {
            "directional": {
                "cautionary": {
                    "fig": "skim cannot sustain full vertical (abstract+concrete) multi-dimensional examination; use full or deep instead",
                    "bog": "skim cannot sustain full horizontal (reflective+acting) multi-dimensional examination; use full or deep instead",
                    "fly-ong": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fly-rog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fly-bog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fip-ong": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fip-rog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fip-bog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "dip-ong": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "dip-rog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "dip-bog": "compound directional requires sustained examination skim cannot provide; use full or deep instead",
                    "fog": "fog requires breadth of abstract examination skim cannot provide; use full or deep instead",
                },
                "cautionary_notes": {
                    "fig": "Conflict: skim brevity limits directional range — completeness governs.",
                    "bog": "Conflict: skim brevity limits directional range — completeness governs.",
                    "fly-ong": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fly-rog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fly-bog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fip-ong": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fip-rog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fip-bog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "dip-ong": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "dip-rog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "dip-bog": "Conflict: skim brevity limits compound directional depth — completeness governs.",
                    "fog": "Conflict: skim brevity limits abstract breadth — completeness governs.",
                },
            },
            "method": {
                "cautionary": {
                    "rigor": "skim constrains response volume; rigor demands disciplined depth — the light pass cannot accommodate rigorous reasoning; expect score-3 "
                    "output",
                    "orbit": "skim constrains response volume; orbit requires multiple distinct trajectories with differing named initial conditions to establish an "
                    "attractor — the light pass cannot accommodate that evidentiary minimum; expect score-3 output",
                }
            },
        },
    },
    "tone": {
        "formally": {
            "channel": {
                "cautionary": {
                    "slack": "tends to feel bureaucratic — slack assumes informal conversational register; use casually or omit tone instead",
                    "sync": "tends to feel over-formal — sync assumes spoken, conversational rhythm; use directly or omit tone instead",
                    "remote": "tends to feel stiff — remote channels assume natural conversational flow; use directly or omit tone instead",
                }
            }
        }
    },
    "topology": {
        "audit": {
            "task": {"natural": ["probe", "diff", "check"]},
            "completeness": {"natural": ["zoom"]},
            "persona_preset": {
                "cautionary": {
                    "fun_mode": "audit+fun_mode tends to produce incoherent output — audit's locally-defensible-claims discipline conflicts with fun_mode's tone "
                    "register; the rigor requirement and the playful register pull in opposite directions"
                }
            },
        },
        "relay": {"channel": {"natural": ["notebook"]}},
        "solo": {
            "persona_preset": {
                "cautionary": {
                    "stakeholder_facilitator": "solo labels each intermediate step with the prior step it closes, which is a derivation record for the author "
                    "rather than a thread a group can follow; stakeholder facilitation needs the carried-forward state named for "
                    "whoever picks it up — use relay topology instead"
                }
            }
        },
        "witness": {
            "completeness": {"natural": ["zoom"]},
            "form": {"natural": ["gate"]},
        },
    },
    "method": {
        "survive": {
            "persona_preset": {
                "cautionary": {
                    "fun_mode": "survive+fun_mode tends to produce incoherent output — survive's adversarial provisional stance (claims treated as unvalidated "
                    "until live exposure) conflicts with fun_mode's playful register; the discipline and the tone pull in opposite directions"
                }
            }
        }
    },
}

# Default completeness token for format-constrained form tokens (ADR-0153).
# When a form token structurally limits response depth and the user has not
# specified a completeness token, the render pipeline uses this value instead
# of the global "full" default. Only define entries where the format's brevity
# constraint is structural — not a user preference.
FORM_DEFAULT_COMPLETENESS: Dict[str, str] = {"commit": "gist"}


@dataclass(frozen=True)
class AxisDoc:
    axis: str
    key: str
    description: str
    group: str | None = None
    flags: FrozenSet[str] = field(default_factory=frozenset)


def axis_key_to_value_map(axis: str) -> dict[str, str]:
    """Return the key->description map for a given axis."""
    return AXIS_KEY_TO_VALUE.get(axis, {})


def axis_key_to_label_map(axis: str) -> dict[str, str]:
    """Return the key->label map for a given axis (ADR-0109)."""
    return AXIS_KEY_TO_LABEL.get(axis, {})


def axis_key_to_kanji_map(
    axis: str,
) -> Union[Dict[str, str], Dict[str, Dict[str, str]]]:
    """Return the key->kanji map for a given axis (ADR-0143).

    For regular axes returns Dict[str, str] (token -> kanji).
    For 'persona' returns Dict[str, Dict[str, str]] (sub-axis -> token -> kanji).
    """
    return AXIS_KEY_TO_KANJI.get(axis, {})


def axis_key_to_category_map(axis: str) -> dict[str, str]:
    """Return the key->category map for a given axis (ADR-0144)."""
    return AXIS_KEY_TO_CATEGORY.get(axis, {})


def axis_category_order(axis: str) -> List[str]:
    """Return the canonical category display order for a given axis (ADR-0144)."""
    return AXIS_CATEGORY_ORDER.get(axis, [])


def axis_key_to_routing_concept_map(axis: str) -> dict[str, str]:
    """Return the key->routing_concept map for a given axis (ADR-0146).

    Returns per-token distilled routing concept phrases. Tokens sharing the same
    phrase form a multi-token routing bullet (e.g. thing+struct → 'Entities/boundaries').
    """
    return AXIS_KEY_TO_ROUTING_CONCEPT.get(axis, {})


def axis_key_to_axis_desc(axis: str) -> str:
    """Return the axis-level description string for empty-state UI panels."""
    return AXIS_KEY_TO_AXIS_DESC.get(axis, "")


def axis_key_to_axis_heuristics(axis: str) -> List[str]:
    """Return axis-level trigger phrases for BM25 indexing."""
    return AXIS_KEY_TO_AXIS_HEURISTICS.get(axis, [])


def get_cross_axis_composition(axis: str, token: str) -> dict:
    """Return the cross-axis composition entry for a given axis+token pair (ADR-0147).

    Returns a dict keyed by partner axis, each value being
    {"natural": [...], "cautionary": {token: warning}}.
    Returns an empty dict if the axis or token has no entry.
    """
    return CROSS_AXIS_COMPOSITION.get(axis, {}).get(token, {})


def axis_docs_for(axis: str) -> list[AxisDoc]:
    """Return AxisDoc objects for a given axis."""
    mapping = axis_key_to_value_map(axis)
    return [
        AxisDoc(axis=axis, key=key, description=desc, group=None, flags=frozenset())
        for key, desc in mapping.items()
    ]


def axis_docs_index() -> dict[str, list[AxisDoc]]:
    """Return AxisDoc entries for all axes."""

    index: dict[str, list[AxisDoc]] = {}
    for axis, mapping in AXIS_KEY_TO_VALUE.items():
        index[axis] = [
            AxisDoc(axis=axis, key=key, description=desc, group=None, flags=frozenset())
            for key, desc in mapping.items()
        ]
    return index


USAGE_PATTERNS: list[dict] = [
    {
        "title": "Decision-Making",
        "command": 'bar build diff thing full spur variants --subject "..."',
        "example": 'bar build diff thing full spur variants --subject "Choose between Redis and Postgres for caching"',
        "desc": "Use when choosing between options or evaluating alternatives",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["spur"],
            "scope": ["thing"],
            "task": ["diff"],
        },
    },
    {
        "title": "Architecture Documentation",
        "command": 'bar build make struct full analysis case --subject "..."',
        "example": 'bar build make struct full analysis case --subject "Document the microservices architecture"',
        "desc": "Use for creating ADRs or documenting architectural decisions",
        "tokens": {
            "completeness": ["full"],
            "form": ["case"],
            "method": ["analysis"],
            "scope": ["struct"],
            "task": ["make"],
        },
    },
    {
        "title": "Explanation/Understanding (Process)",
        "command": 'bar build show time full flow walkthrough --subject "..."',
        "example": 'bar build show time full flow walkthrough --subject "Explain the OAuth authentication flow"',
        "desc": "Use when explaining how something works over time or in sequence",
        "tokens": {
            "completeness": ["full"],
            "form": ["walkthrough"],
            "method": ["flow"],
            "scope": ["time"],
            "task": ["show"],
        },
    },
    {
        "title": "Explanation/Understanding (Concepts)",
        "command": 'bar build show mean full scaffold --subject "..."',
        "example": 'bar build show mean full scaffold --subject "What is eventual consistency?"',
        "desc": "Use when explaining what something means or building conceptual understanding",
        "tokens": {
            "completeness": ["full"],
            "form": ["scaffold"],
            "scope": ["mean"],
            "task": ["show"],
        },
    },
    {
        "title": "Structural Analysis",
        "command": 'bar build probe struct full mapping --subject "..."',
        "example": 'bar build probe struct full mapping --subject "Analyze the database schema relationships"',
        "desc": "Use for understanding relationships, boundaries, and structure",
        "tokens": {
            "completeness": ["full"],
            "method": ["mapping"],
            "scope": ["struct"],
            "task": ["probe"],
        },
    },
    {
        "title": "Problem Diagnosis",
        "command": 'bar build probe fail full diagnose checklist --subject "..."',
        "example": 'bar build probe fail full diagnose checklist --subject "Debug production memory leak"',
        "desc": "Use for troubleshooting and root cause analysis",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "method": ["diagnose"],
            "scope": ["fail"],
            "task": ["probe"],
        },
    },
    {
        "title": "Task Planning",
        "command": 'bar build plan act full converge actions --subject "..."',
        "example": 'bar build plan act full converge actions --subject "Plan the database migration steps"',
        "desc": "Use when breaking down work into actionable steps",
        "tokens": {
            "completeness": ["full"],
            "form": ["actions"],
            "method": ["converge"],
            "scope": ["act"],
            "task": ["plan"],
        },
    },
    {
        "title": "Exploratory Analysis",
        "command": 'bar build probe thing full sweep variants --subject "..."',
        "example": 'bar build probe thing full sweep variants --subject "What are different approaches to state management?"',
        "desc": "Use when surveying possibilities or generating alternatives",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["sweep"],
            "scope": ["thing"],
            "task": ["probe"],
        },
    },
    {
        "title": "Comparison/Tradeoff Analysis",
        "command": 'bar build diff thing full table --subject "..."',
        "example": 'bar build diff thing full table --subject "Compare REST vs GraphQL vs gRPC for our API"',
        "desc": "Use for side-by-side comparison of alternatives with tradeoffs",
        "tokens": {
            "completeness": ["full"],
            "form": ["table"],
            "scope": ["thing"],
            "task": ["diff"],
        },
    },
    {
        "title": "Risk Analysis",
        "command": 'bar build probe fail full adversarial checklist --subject "..."',
        "example": 'bar build probe fail full adversarial checklist --subject "Assess the risk posture of migrating to Kubernetes"',
        "desc": "Use for open-ended risk analysis: 'how risky is this?' or 'assess failure posture'",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "method": ["adversarial"],
            "scope": ["fail"],
            "task": ["probe"],
        },
    },
    {
        "title": "Risk Extraction",
        "command": 'bar build pull fail full checklist --subject "..."',
        "example": 'bar build pull fail full checklist --subject "Deploy payment service on Friday"',
        "desc": "Use when extracting a bounded risk list or summary: 'what are the risks?'. Prefer pull over probe when a risk register or checklist is the deliverable, not an open-ended analysis.",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "scope": ["fail"],
            "task": ["pull"],
        },
    },
    {
        "title": "Quality Evaluation",
        "command": 'bar build check good full analysis checklist --subject "..."',
        "example": 'bar build check good full analysis checklist --subject "Evaluate code review quality standards"',
        "desc": "Use when assessing quality, standards, or success criteria",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "method": ["analysis"],
            "scope": ["good"],
            "task": ["check"],
        },
    },
    {
        "title": "Attributable Coverage (ground + gate + falsify + atomic)",
        "command": 'bar build make ground gate falsify atomic --subject "..."',
        "example": 'bar build make ground gate falsify atomic --subject "Add token_version field through grammar export, Go struct, and SPA layers"',
        "desc": "Use for implementation with attributable coverage — each assertion witnessed by its own failing and passing observations — plus blocking checkpoints and one observable change per step. When the assertions, perturbations, and expected results of a falsification sequence are already established, drive the observe→perturb→observe→restore→observe cycle from a single script so all its results return in one execution rather than one round-trip per step; the resulting records witness their assertions the same as any addressable execution.",
        "tokens": {"method": ["ground", "gate", "falsify", "atomic"], "task": ["make"]},
    },
    {
        "title": "Progressive Refinement Workflow",
        "command": 'bar build probe thing gist sweep variants --subject "..." && bar build probe struct full mapping table --subject "..."',
        "example": 'bar build probe thing gist sweep variants --subject "API design approaches" && bar build probe struct full mapping table --subject "Selected REST API structure"',
        "desc": "Use for multi-step workflows: explore broadly, then analyze deeply",
        "tokens": {
            "completeness": ["gist"],
            "form": ["variants"],
            "method": ["sweep"],
            "scope": ["thing"],
            "task": ["probe"],
        },
    },
    {
        "title": "Conceptual Scaffolding",
        "command": 'bar build show mean full scaffold --subject "..."',
        "example": 'bar build show mean full scaffold --subject "Explain CQRS pattern for beginners"',
        "desc": "Use for building understanding from fundamentals to complex concepts",
        "tokens": {
            "completeness": ["full"],
            "form": ["scaffold"],
            "scope": ["mean"],
            "task": ["show"],
        },
    },
    {
        "title": "Failure Mode Analysis",
        "command": 'bar build probe fail full adversarial variants --subject "..."',
        "example": 'bar build probe fail full adversarial variants --subject "How could the payment system fail under load?"',
        "desc": "Use for systematic analysis of how systems can break",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["adversarial"],
            "scope": ["fail"],
            "task": ["probe"],
        },
    },
    {
        "title": "Success Criteria Definition",
        "command": 'bar build make good full analysis table --subject "..."',
        "example": 'bar build make good full analysis table --subject "Define success criteria for the dashboard redesign"',
        "desc": "Use when establishing measurable quality or success standards",
        "tokens": {
            "completeness": ["full"],
            "form": ["table"],
            "method": ["analysis"],
            "scope": ["good"],
            "task": ["make"],
        },
    },
    {
        "title": "Perspective Analysis",
        "command": 'bar build probe view full sweep variants --subject "..."',
        "example": 'bar build probe view full sweep variants --subject "How do different stakeholders view the monolith migration?"',
        "desc": "Use for understanding multiple viewpoints or stakeholder perspectives",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["sweep"],
            "scope": ["view"],
            "task": ["probe"],
        },
    },
    {
        "title": "Impact Assessment",
        "command": 'bar build probe struct full effects table --subject "..."',
        "example": 'bar build probe struct full effects table --subject "Assess downstream impacts of changing the auth service"',
        "desc": "Use for analyzing ripple effects and dependencies",
        "tokens": {
            "completeness": ["full"],
            "form": ["table"],
            "method": ["effects"],
            "scope": ["struct"],
            "task": ["probe"],
        },
    },
    {
        "title": "Constraint Mapping",
        "command": 'bar build probe thing full dimension table --subject "..."',
        "example": 'bar build probe thing full dimension table --subject "Map technical and business constraints for the mobile app"',
        "desc": "Use for identifying and documenting limitations and requirements",
        "tokens": {
            "completeness": ["full"],
            "form": ["table"],
            "method": ["dimension"],
            "scope": ["thing"],
            "task": ["probe"],
        },
    },
    {
        "title": "Evidence Building",
        "command": 'bar build make good full cite case --subject "..."',
        "example": 'bar build make good full cite case --subject "Build the case for adopting TypeScript"',
        "desc": "Use when making a persuasive argument with supporting evidence",
        "tokens": {
            "completeness": ["full"],
            "form": ["case"],
            "method": ["cite"],
            "scope": ["good"],
            "task": ["make"],
        },
    },
    {
        "title": "Option Generation with Reasoning",
        "command": 'bar build probe thing full spur variants --subject "..."',
        "example": 'bar build probe thing full spur variants --subject "Generate database sharding approaches with pros/cons"',
        "desc": "Use for generating alternatives with detailed reasoning for each",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["spur"],
            "scope": ["thing"],
            "task": ["probe"],
        },
    },
    {
        "title": "Sequential Process Documentation",
        "command": 'bar build make time full flow recipe --subject "..."',
        "example": 'bar build make time full flow recipe --subject "Document the CI/CD pipeline stages"',
        "desc": "Use for documenting step-by-step processes or workflows",
        "tokens": {
            "completeness": ["full"],
            "form": ["recipe"],
            "method": ["flow"],
            "scope": ["time"],
            "task": ["make"],
        },
    },
    {
        "title": "Scenario Simulation",
        "command": 'bar build sim time full walkthrough --subject "..."',
        "example": 'bar build sim time full walkthrough --subject "Simulate what happens during a database failover"',
        "desc": "Use for playing out hypothetical or contingency scenarios",
        "tokens": {
            "completeness": ["full"],
            "form": ["walkthrough"],
            "scope": ["time"],
            "task": ["sim"],
        },
    },
    {
        "title": "Dependency Analysis",
        "command": 'bar build probe struct full depends mapping --subject "..."',
        "example": 'bar build probe struct full depends mapping --subject "Map service dependencies in the microservices architecture"',
        "desc": "Use for understanding and visualizing dependencies and relationships",
        "tokens": {
            "completeness": ["full"],
            "form": ["mapping"],
            "method": ["depends"],
            "scope": ["struct"],
            "task": ["probe"],
        },
    },
    {
        "title": "Summarisation / Extraction",
        "command": 'bar build pull gist struct --subject "..."',
        "example": 'bar build pull gist struct --subject "[long RFC or design document]"',
        "desc": "Use when compressing a long source document into a shorter summary. Prefer pull over show when a SUBJECT document is being compressed: pull extracts a subset, show explains a concept. Heuristic: long SUBJECT to compress → pull; concept to explain without a source → show.",
        "tokens": {"completeness": ["gist"], "scope": ["struct"], "task": ["pull"]},
    },
    {
        "title": "Test Coverage Gap Analysis",
        "command": 'bar build check fail full checklist --subject "..."',
        "example": 'bar build check fail full checklist --subject "Feature: user registration flow"',
        "desc": "Use when identifying missing tests or coverage gaps in existing code. Heuristic: 'what tests are missing?' → check; 'write a test plan' → make.",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "scope": ["fail"],
            "task": ["check"],
        },
    },
    {
        "title": "Test Plan Creation",
        "command": 'bar build make act fail full checklist --subject "..."',
        "example": 'bar build make act fail full checklist --subject "Payment integration feature"',
        "desc": "Use when creating a new test plan or test cases from scratch. Produces a test plan artifact rather than evaluating existing coverage.",
        "tokens": {
            "completeness": ["full"],
            "form": ["checklist"],
            "scope": ["act", "fail"],
            "task": ["make"],
        },
    },
    {
        "title": "Pre-mortem / Inversion Exercise",
        "command": 'bar build probe fail full inversion variants --subject "..."',
        "example": 'bar build probe fail full inversion variants --subject "Our Q4 launch plan"',
        "desc": "Use when assuming failure and working backward to identify causes. Frames the exercise as: 'assume this has failed — what went wrong?' Pairs naturally with planning and architecture review tasks.",
        "tokens": {
            "completeness": ["full"],
            "form": ["variants"],
            "method": ["inversion"],
            "scope": ["fail"],
            "task": ["probe"],
        },
    },
    {
        "title": "Comprehensive Assessment (Multi-Scope)",
        "command": 'bar build check <scope> full <method> --subject "..."',
        "example": 'bar build check good full analysis --subject "Assess codebase quality"',
        "desc": "Use for multi-faceted assessments that span quality (good), fragility (fail), and structure (struct). When the task requires multiple analytical lenses, prioritize by primary concern or analyze sequentially: quality-first (good), risk-first (fail), or architecture-first (struct).",
        "tokens": {"completeness": ["full"], "task": ["check"]},
    },
    {
        "title": "Evaluation with Falsification",
        "command": 'bar build check fail full verify --subject "..."',
        "example": 'bar build check fail full verify --subject "Evaluate the proposed caching strategy"',
        "desc": "Use when evaluating claims by actively searching for ways they could be wrong. Combines verify (falsification pressure) with scope=fail (failure modes and fragility). Best for: reviewing designs, validating assumptions, stress-testing proposals.",
        "tokens": {
            "completeness": ["full"],
            "method": ["verify"],
            "scope": ["fail"],
            "task": ["check"],
        },
    },
    {
        "title": "Plain Prose Output",
        "command": 'bar build show <scope> full plain --subject "..."',
        "example": 'bar build show mean full plain --subject "Explain the authorization model"',
        "desc": "Use when the response must be plain prose — no lists, bullets, or tables. The plain channel explicitly suppresses structural decoration. Heuristic: 'no bullets', 'no formatting', 'plain prose', 'flowing paragraphs' → add plain channel to any task.",
        "tokens": {"channel": ["plain"], "completeness": ["full"], "task": ["show"]},
    },
    {
        "title": "Synchronous Session Plan",
        "command": 'bar build plan act full sync --subject "..."',
        "example": 'bar build plan act full sync --subject "Design sprint kickoff — 3h with context, problem framing, and ideation"',
        "desc": "Use when the output should be a synchronous session plan with agenda, timing slots, and facilitation cues for real-time use. Heuristic: 'session plan', 'live workshop', 'meeting agenda with timing', 'facilitation script for live session' → sync channel. Combine with facilitate form when facilitator role is explicit.",
        "tokens": {
            "channel": ["sync"],
            "completeness": ["full"],
            "scope": ["act"],
            "task": ["plan"],
        },
    },
    {
        "title": "Handoff / Continuation",
        "command": 'bar build make relay full --subject "..."',
        "example": 'bar build make relay full --subject "Design the API contract for the payment service"',
        "desc": "Use when producing an artifact another person or agent will continue from without prior context",
        "tokens": {"completeness": ["full"], "task": ["make"], "topology": ["relay"]},
    },
]


def get_usage_patterns() -> list[dict]:
    """Return the USAGE_PATTERNS list (ADR-0134 SSOT)."""
    return USAGE_PATTERNS


# ADR-0155: Structured metadata for axis tokens (same shape as task token metadata).
class AxisTokenDistinction(TypedDict):
    token: str
    note: str


class AxisTokenMetadata(TypedDict, total=False):
    definition: str
    heuristics: list[str]
    distinctions: list[AxisTokenDistinction]


# Nested dict keyed by axis then token. Populated axis-by-axis in T-3–T-8.
AXIS_TOKEN_METADATA: dict[str, dict[str, AxisTokenMetadata]] = {
    "channel": {
        "adr": {
            "distinctions": [
                {
                    "note": "adr = one decision with its context and consequences as a standalone document; ledger = running record under fixed headings, written to a persistent "
                    "file",
                    "token": "ledger",
                },
                {
                    "note": "adr = architecture decision record; skill = reusable agent skill definition",
                    "token": "skill",
                },
                {
                    "note": "adr = architecture decision record; agent = autonomous subprocess specification",
                    "token": "agent",
                },
            ],
            "heuristics": [
                "write an ADR",
                "architecture decision record",
                "ADR format",
                "decision record",
                "record this decision formally for version control",
            ],
        },
        "agent": {
            "distinctions": [
                {
                    "note": "skill = session-scoped reusable instruction; agent = persistent autonomous subprocess definition",
                    "token": "skill",
                },
                {
                    "note": "adr = architecture decision record; agent = autonomous subprocess specification",
                    "token": "adr",
                },
            ],
            "heuristics": [
                "define an agent",
                "agent definition",
                "write an agent",
                "agent spec",
                "create an agent",
                "agent configuration",
                "autonomous agent",
                "subagent definition",
                "what triggers this agent",
                "what tools does the agent have access to",
                "what are the agent's failure conditions",
                "what is the agent not allowed to do",
                "what is the agent's termination condition",
            ],
        },
        "aloud": {
            "distinctions": [
                {
                    "note": "aloud = spoken via system TTS command; plain = plain text displayed inline",
                    "token": "plain",
                },
                {
                    "note": "aloud = auditory delivery via TTS; github = visual delivery to GitHub via gh CLI",
                    "token": "github",
                },
                {
                    "note": "aloud = auditory delivery via TTS; hunk = visual delivery via Hunk diff session",
                    "token": "hunk",
                },
            ],
            "heuristics": [
                "say this out loud",
                "read this to me",
                "speak the result",
                "narrate this",
                "read aloud",
                "tts this",
                "speak it",
                "read it out",
            ],
        },
        "browse": {
            "distinctions": [
                {
                    "note": "browse = drive a live browser via the agent-browser CLI (navigate, click, read); hunk = deliver via a Hunk diff review session",
                    "token": "hunk",
                },
                {
                    "note": "browse = act on a live browser via agent-browser skills; canvas = render named shapes and connections via a canvas agent",
                    "token": "canvas",
                },
            ],
            "heuristics": [
                "drive the browser",
                "use agent-browser",
                "automate the browser",
                "navigate the page",
                "click through the site",
                "read the page with a browser",
                "browser automation",
            ],
        },
        "canvas": {
            "distinctions": [
                {
                    "note": "sketch = D2 diagram source, not for canvas rendering",
                    "token": "sketch",
                },
                {
                    "note": "diagram = Mermaid code for a Mermaid renderer; canvas = named shapes and connections for a canvas rendering agent that draws them onto a live "
                    "canvas document",
                    "token": "diagram",
                },
                {
                    "note": "draw = ASCII spatial arrangement rendered as text in the response, human-readable only; canvas = named shapes and connections handed to a rendering "
                    "agent that produces a canvas document outside the response",
                    "token": "draw",
                },
                {
                    "note": "canvas = render named shapes and connections via a canvas agent; browse = act on a live browser via agent-browser skills",
                    "token": "browse",
                },
            ],
            "heuristics": [
                "draw this",
                "put this on a canvas",
                "visualize as shapes",
                "render as a diagram in tldraw",
                "render to the tldraw-offline canvas skill",
                "canvas view of this",
            ],
        },
        "code": {
            "distinctions": [
                {
                    "note": "code = notation chosen by the task as the complete output; html = notation fixed to semantic HTML as the complete output",
                    "token": "html",
                },
                {
                    "note": "code = notation chosen by the task; shellscript = shell notation, written to run as given",
                    "token": "shellscript",
                },
                {
                    "note": "code = one code artifact; notebook = ordered markdown and code cells for stepwise execution and exploration",
                    "token": "notebook",
                },
                {
                    "note": "code = implementation only; demo = observed output of that implementation",
                    "token": "demo",
                },
                {
                    "note": "code = executable implementation; formal = non-executable specification describing what must be true",
                    "token": "formal",
                },
            ],
            "heuristics": [
                "just the code",
                "code only",
                "no explanation, just the implementation",
                "output code only",
                "code without prose",
                "just the markup",
                "implementation without explanation",
            ],
        },
        "codetour": {
            "distinctions": [
                {
                    "note": "codetour = ordered steps that point at locations in existing source, each with commentary; notebook = cells that carry their own runnable code",
                    "token": "notebook",
                }
            ],
            "heuristics": [
                "codetour",
                "VS Code tour",
                "code tour file",
                "interactive code walkthrough",
                "create a codetour",
            ],
        },
        "demo": {
            "distinctions": [
                {
                    "note": "witness (topology) = constraint on Claude's own observation behavior; demo = channel producing a human-reviewer evidence artifact",
                    "token": "witness",
                },
                {
                    "note": "code = implementation only; demo = observed output of that implementation",
                    "token": "code",
                },
                {
                    "note": "demo = the result captured from running a script; shellscript = the executable script",
                    "token": "shellscript",
                },
                {
                    "note": "plain = suppresses formatting; demo = formatting governed by reviewer legibility",
                    "token": "plain",
                },
                {
                    "note": "sync = session plan with timing cues; demo = fixed-at-capture evidence, no timing",
                    "token": "sync",
                },
                {
                    "note": "ghost (form) = structure the response as an action-and-result trace; demo (channel) = that trace IS the evidence artifact, literal and "
                    "reviewer-interpretable. demo subsumes ghost's requirement, so choose ghost alone when the trace is a structure rather than the deliverable",
                    "token": "ghost",
                },
                {
                    "note": "demo = emit a self-contained evidence artifact; hunk = deliver findings via live Hunk diff session comments",
                    "token": "hunk",
                },
            ],
            "heuristics": [
                "attach to the PR",
                "proof of life",
                "show it works",
                "demonstrate the change",
                "before and after",
                "show the output",
                "here's what it produced",
                "evidence for reviewers",
                "show don't tell",
                "what does this actually do",
            ],
        },
        "diagram": {
            "distinctions": [
                {
                    "note": "diagram = Mermaid format; sketch = D2 diagram format",
                    "token": "sketch",
                },
                {
                    "note": "diagram = Mermaid source that a renderer lays out; svg = shapes and paths written directly as vector markup",
                    "token": "svg",
                },
                {
                    "note": "diagram = Mermaid code for a Mermaid renderer; canvas = named shapes and connections for a canvas rendering agent that draws them onto a live "
                    "canvas document",
                    "token": "canvas",
                },
                {
                    "note": "diagram = structural/relational Mermaid output (nodes and edges); chart = data visualization with quantities encoded spatially",
                    "token": "chart",
                },
                {
                    "note": "diagram (channel) = Mermaid code, machine-parseable; draw (channel) = spatial ASCII prose, human-readable",
                    "token": "draw",
                },
                {
                    "note": "diagram = visual representation (Mermaid/D2); formal = textual notation (type signatures, invariants, constraints)",
                    "token": "formal",
                },
                {
                    "note": "diagram (channel) = Mermaid/D2 code as output; visual (method) = spatial framing of ideas that can be expressed in any output format including "
                    "prose — visual is about topology of thought, diagram is about rendering format",
                    "token": "visual",
                },
            ],
            "heuristics": [
                "diagram",
                "Mermaid diagram",
                "draw a diagram",
                "flowchart",
                "sequence diagram",
                "draw this out",
                "architecture diagram in Mermaid",
                "as a diagram",
            ],
        },
        "draw": {
            "distinctions": [
                {
                    "note": "diagram (channel) = Mermaid code, machine-parseable; draw (channel) = spatial ASCII prose, human-readable",
                    "token": "diagram",
                },
                {
                    "note": "sketch (channel) = D2 diagram source; draw (channel) = freehand ASCII spatial layout without a schema",
                    "token": "sketch",
                },
                {
                    "note": "visual (method) = frame ideas spatially regardless of output format; draw (channel) = deliver that framing as ASCII spatial layout",
                    "token": "visual",
                },
                {
                    "note": "draw = ASCII spatial arrangement rendered as text in the response, human-readable only; canvas = named shapes and connections handed to a rendering "
                    "agent that produces a canvas document outside the response",
                    "token": "canvas",
                },
            ],
            "heuristics": [
                "ASCII diagram",
                "boxes and arrows",
                "spatial layout",
                "ASCII layout",
                "hand-drawn style",
                "rough diagram",
                "text-based visual",
                "ASCII art",
                "prose diagram",
            ],
        },
        "formal": {
            "distinctions": [
                {
                    "note": "code = executable implementation; formal = non-executable specification describing what must be true",
                    "token": "code",
                },
                {
                    "note": "diagram = visual representation (Mermaid/D2); formal = textual notation (type signatures, invariants, constraints)",
                    "token": "diagram",
                },
                {
                    "note": "sketch = D2 visual diagram; formal = textual specification notation",
                    "token": "sketch",
                },
                {
                    "note": "formal (channel) = governs notation style; axiom (form) = governs content structure — what constraints are named and what each rules out",
                    "token": "axiom",
                },
                {
                    "note": "formal = states properties the thing must satisfy; exhibit = states the thing itself",
                    "token": "exhibit",
                },
            ],
            "heuristics": [
                "formal notation",
                "type signatures",
                "interface specification",
                "what are the invariants",
                "formal specification",
                "preconditions and postconditions",
                "behavioral constraints",
                "type-level specification",
                "protocol definition",
                "structural invariants",
            ],
        },
        "gherkin": {
            "distinctions": [
                {
                    "note": "gherkin = scenario notation as the complete output; jira = Jira markup dialect applied to the content",
                    "token": "jira",
                },
                {
                    "note": "gherkin = fixed Given/When/Then notation; test = any encoding, outcome given as the case presents it",
                    "token": "test",
                },
            ],
            "heuristics": [
                "Gherkin format",
                "Given/When/Then",
                "BDD scenarios",
                "acceptance tests in Gherkin",
                "feature file",
                "BDD test cases",
            ],
        },
        "github": {
            "distinctions": [
                {
                    "note": "github = deliver output to GitHub via gh CLI; slack = deliver output to Slack",
                    "token": "slack",
                },
                {
                    "note": "github = post to GitHub; store = write to any durable storage medium",
                    "token": "store",
                },
                {
                    "note": "github = visual delivery to GitHub via gh CLI; aloud = auditory delivery via TTS",
                    "token": "aloud",
                },
                {
                    "note": "github = deliver to GitHub via the gh CLI; notion = deliver to Notion via the ntn CLI",
                    "token": "notion",
                },
            ],
            "heuristics": [
                "post to GitHub",
                "add a GitHub comment",
                "create a GitHub issue",
                "open an issue",
                "comment on the PR",
                "post this to GitHub",
                "gh comment",
                "deliver to GitHub",
            ],
        },
        "html": {
            "distinctions": [
                {
                    "note": "html = semantic document structure (headings, lists, tables) read as a page; svg = drawn shapes and paths rendered as a vector graphic",
                    "token": "svg",
                },
                {
                    "note": "html = notation fixed to semantic HTML as the complete output; code = notation chosen by the task as the complete output",
                    "token": "code",
                },
            ],
            "heuristics": [
                "HTML output",
                "semantic HTML",
                "as HTML",
                "output as a webpage",
                "HTML page",
                "HTML only",
            ],
        },
        "hunk": {
            "distinctions": [
                {
                    "note": "hunk = deliver findings via live Hunk diff session comments; demo = emit a self-contained evidence artifact",
                    "token": "demo",
                },
                {
                    "note": "hunk = deliver via Hunk session CLI; store = write output to any durable storage medium",
                    "token": "store",
                },
                {
                    "note": "hunk = visual delivery via Hunk diff session; aloud = auditory delivery via TTS",
                    "token": "aloud",
                },
                {
                    "note": "hunk = deliver via a Hunk diff review session; browse = drive a live browser via the agent-browser CLI (navigate, click, read)",
                    "token": "browse",
                },
            ],
            "heuristics": [
                "review in hunk",
                "leave hunk comments",
                "add comments to hunk",
                "deliver via hunk",
                "hunk review",
                "annotate in hunk",
                "post to hunk",
            ],
        },
        "image": {
            "distinctions": [
                {
                    "note": "image = static image generation; video = video generation",
                    "token": "video",
                }
            ],
            "heuristics": [
                "generate an image",
                "create an image",
                "make an image of",
                "I want an image of",
                "image of",
                "DALL-E",
                "Midjourney",
                "Stable Diffusion",
            ],
        },
        "jira": {
            "distinctions": [
                {
                    "note": "jira = Jira markup dialect applied to the content; gherkin = scenario notation as the complete output",
                    "token": "gherkin",
                },
                {
                    "note": "jira = markup for a ticketing destination (headings, lists, panels); slack = markup for a chat destination (mentions, code blocks)",
                    "token": "slack",
                },
            ],
            "heuristics": [
                "Jira format",
                "Jira markup",
                "format for Jira",
                "Jira ticket format",
                "for a Jira comment",
                "use Jira markup",
            ],
        },
        "ledger": {
            "distinctions": [
                {
                    "note": "store (channel) = persist whatever the response would have been; ledger (channel) = persist only categorized "
                    "facts/decisions/constraints/open-questions — ledger implies both persistence and a fixed structure",
                    "token": "store",
                },
                {
                    "note": "snap (form) = one-time state snapshot for resumption; ledger (channel) = continuously-maintained categorized record that grows across turns",
                    "token": "snap",
                },
                {
                    "note": "ledger = running record under fixed headings, written to a persistent file; adr = one decision with its context and consequences as a standalone "
                    "document",
                    "token": "adr",
                },
            ],
            "heuristics": [
                "keep a ledger",
                "maintain a ledger",
                "write to a ledger file",
                "reduce context compaction",
                "capture facts and decisions",
                "log decisions and constraints",
                "I want to clear context and resume",
                "fire and forget context tracking",
                "persistent structured notes",
                "categorize as we go",
            ],
        },
        "notebook": {
            "distinctions": [
                {
                    "note": "notebook = ordered markdown and code cells for stepwise execution and exploration; code = one code artifact",
                    "token": "code",
                },
                {
                    "note": "notebook = cells that carry their own runnable code; codetour = ordered steps that point at locations in existing source, each with commentary",
                    "token": "codetour",
                },
            ],
            "heuristics": [
                "Jupyter notebook",
                "notebook format",
                "as a notebook",
                ".ipynb",
                "runnable notebook",
                "notebook with code cells",
                "data exploration notebook",
                "interactive notebook",
            ],
        },
        "notion": {
            "distinctions": [
                {
                    "note": "notion = deliver to Notion via the ntn CLI (read or write); store = write to any durable storage medium",
                    "token": "store",
                },
                {
                    "note": "notion = deliver to Notion via the ntn CLI; github = deliver to GitHub via the gh CLI",
                    "token": "github",
                },
            ],
            "heuristics": [
                "post to Notion",
                "write to Notion",
                "read from Notion",
                "update a Notion page",
                "add to my Notion database",
                "deliver to Notion",
                "put this in Notion",
            ],
        },
        "plain": {
            "distinctions": [
                {
                    "note": "plain = plain text displayed inline; aloud = spoken via system TTS command",
                    "token": "aloud",
                },
                {
                    "note": "plain = suppresses formatting; demo = formatting governed by reviewer legibility",
                    "token": "demo",
                },
                {
                    "note": "plain = prose in natural paragraphs as a delivery format (channel); tight = concise dense prose style (form) that avoids filler",
                    "token": "tight",
                },
            ],
            "heuristics": [
                "no bullets",
                "no formatting",
                "plain prose",
                "continuous prose",
                "flowing paragraphs",
                "paragraph form",
            ],
        },
        "presenterm": {
            "distinctions": [
                {
                    "note": "presenterm = actual slide deck artifact; sync = session plan with timing cues",
                    "token": "sync",
                }
            ],
            "heuristics": [
                "presenterm deck",
                "slide deck",
                "presentation slides",
                "create slides",
                "slide format",
                "multi-slide deck",
                "presentation",
            ],
        },
        "remote": {
            "distinctions": [
                {
                    "note": "remote = instructions and interaction hints that work over video, voice or screen sharing; sync = a session's agenda, steps and cues",
                    "token": "sync",
                }
            ],
            "heuristics": [
                "remote delivery",
                "distributed session",
                "video call context",
                "screen sharing",
                "remote-friendly",
            ],
        },
        "shellscript": {
            "distinctions": [
                {
                    "note": "shellscript = shell notation, written to run as given; code = notation chosen by the task",
                    "token": "code",
                },
                {
                    "note": "shellscript = the executable script; demo = the result captured from running it",
                    "token": "demo",
                },
            ],
            "heuristics": [
                "shell script",
                "bash script",
                "write a script",
                "automate this with a shell script",
                "script format",
                "shell code only",
            ],
        },
        "sketch": {
            "distinctions": [
                {
                    "note": "sketch = D2 diagram format; diagram = Mermaid format",
                    "token": "diagram",
                },
                {
                    "note": "sketch = D2 source that a renderer lays out; svg = shapes and paths written directly as vector markup",
                    "token": "svg",
                },
                {
                    "note": "sketch = D2 visual diagram; formal = textual specification notation",
                    "token": "formal",
                },
                {
                    "note": "sketch (channel) = D2 diagram source; draw (channel) = freehand ASCII spatial layout without a schema",
                    "token": "draw",
                },
                {
                    "note": "sketch = D2 diagram source for a D2 renderer; canvas = named shapes and connections handed to the canvas rendering agent",
                    "token": "canvas",
                },
            ],
            "heuristics": [
                "D2 diagram",
                "D2 format",
                "sketch diagram",
                "d2 source",
                "diagram in D2 language",
                "draw this as a D2 sketch",
                "architecture sketch in D2",
                "generate D2 markup",
            ],
        },
        "skill": {
            "distinctions": [
                {
                    "note": "adr = architecture decision record; skill = reusable agent skill definition",
                    "token": "adr",
                },
                {
                    "note": "skill = session-scoped reusable instruction; agent = persistent autonomous subprocess definition",
                    "token": "agent",
                },
            ],
            "heuristics": [
                "write a skill for this",
                "create a skill",
                "skill definition",
                "add this as a skill",
                "make this a skill",
                "save as a skill",
                "turn this into a skill",
                "reusable agent skill",
                "when should this skill be loaded",
                "what does this skill not cover",
                "which other skills does this interact with",
                "how much context does this skill consume",
            ],
        },
        "slack": {
            "distinctions": [
                {
                    "note": "slack = markup for a chat destination (mentions, code blocks); jira = markup for a ticketing destination (headings, lists, panels)",
                    "token": "jira",
                },
                {
                    "note": "slack = chat-destination markup in the response; github = delivery to GitHub via the gh CLI",
                    "token": "github",
                },
            ],
            "heuristics": [
                "Slack format",
                "format for Slack",
                "post this to Slack",
                "Slack message",
                "Slack-friendly format",
                "for a Slack post",
            ],
        },
        "store": {
            "distinctions": [
                {
                    "note": "snap (form) = structure content as a save-state artifact; store (channel) = deliver output to durable storage — they compose naturally",
                    "token": "snap",
                },
                {
                    "note": "store = write to any durable storage medium; github = post to GitHub",
                    "token": "github",
                },
                {
                    "note": "store = write output to any durable storage medium; hunk = deliver via Hunk session CLI",
                    "token": "hunk",
                },
                {
                    "note": "store (channel) = persist whatever the response would have been; ledger (channel) = persist only categorized "
                    "facts/decisions/constraints/open-questions — ledger implies both persistence and a fixed structure",
                    "token": "ledger",
                },
                {
                    "note": "store = write to any durable storage medium; notion = deliver to Notion via the ntn CLI (read or write)",
                    "token": "notion",
                },
                {
                    "note": "store = persist output to durable storage; zettel = structure output as nn Zettelkasten note(s)",
                    "token": "zettel",
                },
            ],
            "heuristics": [
                "save this to disk",
                "write this to a file",
                "persist this",
                "store this",
                "save to memory",
                "keep saving as we go",
                "I want to be able to find this later",
                "make it findable later",
                "save it somewhere",
                "also write it out",
            ],
        },
        "svg": {
            "distinctions": [
                {
                    "note": "svg = drawn shapes and paths rendered as a vector graphic; html = semantic document structure (headings, lists, tables) read as a page",
                    "token": "html",
                },
                {
                    "note": "svg = shapes and paths written directly as vector markup; diagram = Mermaid source that a renderer lays out",
                    "token": "diagram",
                },
                {
                    "note": "svg = shapes and paths written directly as vector markup; sketch = D2 source that a renderer lays out",
                    "token": "sketch",
                },
            ],
            "heuristics": [
                "SVG format",
                "as SVG",
                "SVG output",
                "output as SVG",
                "SVG markup only",
                "create an SVG",
            ],
        },
        "sync": {
            "distinctions": [
                {
                    "note": "sync = session plan with timing cues; presenterm = actual slide deck artifact",
                    "token": "presenterm",
                },
                {
                    "note": "sync = a session's agenda, steps and cues; remote = instructions and interaction hints that work over video, voice or screen sharing",
                    "token": "remote",
                },
                {
                    "note": "sync = session plan with timing cues; demo = fixed-at-capture evidence, no timing",
                    "token": "demo",
                },
            ],
            "heuristics": [
                "session plan",
                "live workshop agenda",
                "meeting agenda with timing cues",
                "synchronous workshop plan",
                "timed agenda for a live session",
                "plan for a real-time meeting",
                "schedule with time blocks",
                "agenda with facilitation timing",
            ],
        },
        "video": {
            "distinctions": [
                {
                    "note": "video = video generation; image = static image generation",
                    "token": "image",
                }
            ],
            "heuristics": [
                "generate a video",
                "create a video",
                "make a video of",
                "I want a video of",
                "video of",
                "Sora",
                "Runway",
                "Pika",
                "Kling",
            ],
        },
        "zettel": {
            "distinctions": [
                {
                    "note": "store = persist output to durable storage; zettel = structure output as nn Zettelkasten note(s)",
                    "token": "store",
                }
            ],
            "heuristics": [
                "save this as a note",
                "capture this idea",
                "add to my zettelkasten",
                "nn note",
                "create a zettel",
                "note this down",
                "capture for later",
                "add to notes",
                "multiple notes",
            ],
        },
    },
    "completeness": {
        "deep": {
            "distinctions": [
                {
                    "note": "deep = depth within a focused scope; max = exhaustive across all relevant coverage",
                    "token": "max",
                },
                {
                    "note": "deep = substantial depth within scope; full = breadth across major aspects",
                    "token": "full",
                },
                {
                    "note": "deep = how much depth any part receives once covered; descend = which part is covered first and how far before moving on",
                    "token": "descend",
                },
            ],
            "heuristics": [
                "go deep",
                "really dig in",
                "thorough analysis",
                "don't skip the nuances",
                "unpack this fully",
                "I want the details",
                "deep dive",
                "depth over breadth",
            ],
        },
        "descend": {
            "distinctions": [
                {
                    "note": "descend = order of coverage, each part completed before the next begins; full = every part carried to one depth, no part completed ahead of "
                    "the others",
                    "token": "full",
                },
                {
                    "note": "descend = which part is covered first and how far before moving on; deep = how much depth any part receives once covered",
                    "token": "deep",
                },
                {
                    "note": "descend = the remaining parts are deferred and still covered later; narrow = the remaining parts are excluded and never covered",
                    "token": "narrow",
                },
                {
                    "note": "descend = order fixed in advance, each part taken to completion; grow = depth added only where the analysis demands it",
                    "token": "grow",
                },
                {
                    "note": "descend = complete each part of the subject before starting the next; fixpoint = reapply the active instructions to what the response "
                    "produced until no instance remains",
                    "token": "fixpoint",
                },
            ],
            "heuristics": [
                "depth-first",
                "one at a time, all the way through",
                "finish this before moving on",
                "vertical slice",
                "end-to-end on one case",
                "walking skeleton",
                "complete one feature through every layer",
                "don't leave half-finished work",
                "fully resolve each item before the next",
            ],
        },
        "fixpoint": {
            "distinctions": [
                {
                    "note": "fixpoint = repeat the active instructions over the response's own output until a pass finds nothing left to act on, so several passes may be "
                    "needed; absorb (method) = one application is enough and repeating adds no effect",
                    "token": "absorb",
                },
                {
                    "note": "fixpoint = repeat the active instructions over the response's own output until a pass finds nothing left to act on; max = cover every "
                    "element and derivable sub-element of the subject, omissions are errors",
                    "token": "max",
                },
                {
                    "note": "fixpoint = reapply the active instructions to what the response produced until no instance remains; descend = complete each part of the "
                    "subject before starting the next",
                    "token": "descend",
                },
                {
                    "note": "fixpoint = repeat the active instructions over the response's own output until a pass finds nothing left to act on, so it can converge over "
                    "an incomplete first production; full = address every named element of the subject once, one level deep",
                    "token": "full",
                },
            ],
            "heuristics": [
                "keep going until nothing is left",
                "repeat until it stops changing",
                "iterate until stable",
                "apply it recursively",
                "all the way down",
                "until no more changes",
                "run to closure",
                "keep applying until nothing new turns up",
            ],
        },
        "full": {
            "distinctions": [
                {
                    "note": "full = every named element of the subject, one level deep; mirror = every class of a reference's content or behavior is reached, unreached "
                    "classes are named, and subject parts with no counterpart are listed",
                    "token": "mirror",
                },
                {
                    "note": "full = thorough normal coverage; max = treat omissions as errors",
                    "token": "max",
                },
                {
                    "note": "full = breadth across major aspects; deep = substantial depth within scope",
                    "token": "deep",
                },
                {
                    "note": "full = every part carried to one depth, no part completed ahead of the others; descend = each part completed before the next begins",
                    "token": "descend",
                },
                {
                    "note": "full = address every named element of the subject once, one level deep; fixpoint = repeat the active instructions over the response's own output "
                    "until a pass finds nothing left to act on",
                    "token": "fixpoint",
                },
                {
                    "note": "full = uniform thorough coverage across all aspects; ration = depth proportionate to a named score, minimal on the tail",
                    "token": "ration",
                },
                {
                    "note": "full = uniform thorough coverage at consistent grain; zoom = resolution adapts to span magnitude",
                    "token": "zoom",
                },
            ],
            "heuristics": [
                "complete",
                "comprehensive",
                "cover everything important",
                "thorough",
                "full picture",
                "don't leave anything major out",
                "complete treatment",
                "breadth-first",
                "breadth over depth",
                "one level at a time",
                "survey everything before going deeper",
                "same depth across the board",
            ],
        },
        "gist": {
            "distinctions": [
                {
                    "note": "gist = brief but complete; skim = light pass, may miss non-obvious issues",
                    "token": "skim",
                },
                {
                    "note": "gist = condense content to its main points; gloss = compress an unfamiliar system into a tractable representation for someone who needs to "
                    "understand and intervene, explicitly naming what is lost",
                    "token": "gloss",
                },
                {
                    "note": "gist = brief summary of everything; prime = selects highest-leverage subset and writes closure statement",
                    "token": "prime",
                },
            ],
            "heuristics": [
                "quick summary",
                "overview",
                "brief",
                "tldr",
                "just the main points",
                "high-level",
                "standup update",
                "just the gist",
            ],
        },
        "grow": {
            "distinctions": [
                {
                    "note": "grow = start minimal and expand on demand; minimal = keep output minimal throughout",
                    "token": "minimal",
                },
                {
                    "note": "grow = dynamic — justifies each expansion; max = static — exhaust all coverage from the start",
                    "token": "max",
                },
                {
                    "note": "grow = depth added only where the analysis demands it; descend = order fixed in advance, each part taken to completion",
                    "token": "descend",
                },
                {
                    "note": "grow = the demand for added depth comes from the analysis; lazy = the demand for a choice comes from a later step that consumes its result",
                    "token": "lazy",
                },
                {
                    "note": "grow = expand only where analysis explicitly demands it; ration = allocate depth by a named score, leaving the low-scoring tail at minimal depth",
                    "token": "ration",
                },
                {
                    "note": "grow = depth expands only where analysis explicitly demands it; zoom = interval size scales with span",
                    "token": "zoom",
                },
                {
                    "note": "grow = expands on demand under analysis pressure; prime = pre-commits to a ranked subset, never expands beyond it",
                    "token": "prime",
                },
            ],
            "heuristics": [
                "expand only when needed",
                "grow as needed",
                "start simple and elaborate",
                "disciplined expansion",
                "justify each elaboration",
                "minimal unless warranted",
                "add depth only where analysis demands",
            ],
        },
        "max": {
            "distinctions": [
                {
                    "note": "max = exhaustive coverage of the subject itself, omissions are errors; mirror = coverage measured against a reference in both directions, with "
                    "unreached classes named",
                    "token": "mirror",
                },
                {
                    "note": "max = every relevant item, omissions are errors; full = thorough normal coverage",
                    "token": "full",
                },
                {
                    "note": "max = exhaustive across all relevant coverage; deep = depth within a focused scope",
                    "token": "deep",
                },
                {
                    "note": "max = cover every element and derivable sub-element of the subject, omissions are errors; fixpoint = repeat the active instructions over the "
                    "response's own output until a pass finds nothing left to act on",
                    "token": "fixpoint",
                },
                {
                    "note": "max = static — exhaust all coverage from the start; grow = dynamic — justifies each expansion",
                    "token": "grow",
                },
                {
                    "note": "max (completeness) = every distinct question, option, support and objection gets a node, omissions are errors; ibis (form) = the shape of the "
                    "map. Use max for a map of every distinct argument, or gist for a compact one",
                    "token": "ibis",
                },
                {
                    "note": "max = fine grain everywhere regardless of span; zoom = grain scales with span in both directions",
                    "token": "zoom",
                },
            ],
            "heuristics": [
                "be exhaustive",
                "miss nothing",
                "everything relevant",
                "leave nothing out",
                "as complete as possible",
                "comprehensive and exhaustive",
                "cover every case",
                "I need everything",
            ],
        },
        "minimal": {
            "distinctions": [
                {
                    "note": "minimal = smallest valid answer to the request; narrow = restrict to a small topic slice",
                    "token": "narrow",
                },
                {
                    "note": "minimal = the smallest answer that satisfies the request; prune = the smallest subject that still serves its stated purpose",
                    "token": "prune",
                },
                {
                    "note": "minimal = keep output minimal throughout; grow = start minimal and expand on demand",
                    "token": "grow",
                },
            ],
            "heuristics": [
                "minimal change",
                "just what's needed",
                "no more than necessary",
                "smallest fix",
                "keep it small",
                "just the minimum",
                "don't add anything extra",
                "bare minimum",
                "only what I asked for",
            ],
        },
        "mirror": {
            "distinctions": [
                {
                    "note": "mirror = take the classes of a reference's behavior as the coverage scope, naming unreached classes; earn = classify each difference from a "
                    "reference as warranted or not",
                    "token": "earn",
                },
                {
                    "note": "mirror = every class of a reference's content or behavior is reached, unreached classes are named, and subject parts with no counterpart are "
                    "listed; full = every named element of the subject, one level deep",
                    "token": "full",
                },
                {
                    "note": "mirror = coverage measured against a reference in both directions, with unreached classes named; max = exhaustive coverage of the subject "
                    "itself, omissions are errors",
                    "token": "max",
                },
            ],
            "heuristics": [
                "same as the original",
                "does the revision match the source",
                "what did we not check against the original",
                "port with parity",
                "class by class against the old one",
                "behavioral parity",
            ],
        },
        "narrow": {
            "distinctions": [
                {
                    "note": "narrow = very small slice of topic; minimal = smallest answer",
                    "token": "minimal",
                },
                {
                    "note": "narrow = the remaining parts are excluded and never covered; descend = the remaining parts are deferred and still covered later",
                    "token": "descend",
                },
                {
                    "note": "narrow = restrict scope of discussion; redact = full scope preserved, named sensitive categories removed from content",
                    "token": "redact",
                },
            ],
            "heuristics": [
                "specifically",
                "only about",
                "just this part",
                "restricted to",
                "nothing beyond",
                "only X",
            ],
        },
        "prime": {
            "distinctions": [
                {
                    "note": "prime = ranks by learning leverage, stops at functional competence; ration = allocates coverage depth by a named situational score (e.g. stakes "
                    "= consequence × uncertainty)",
                    "token": "ration",
                },
                {
                    "note": "prime = selects highest-leverage subset and writes closure statement; gist = brief summary of everything",
                    "token": "gist",
                },
                {
                    "note": "prime = pre-commits to a ranked subset, never expands beyond it; grow = expands on demand under analysis pressure",
                    "token": "grow",
                },
                {
                    "note": "prime = deliberate high-ROI selection with explicit threshold; skim = light pass over everything",
                    "token": "skim",
                },
            ],
            "heuristics": [
                "give me the 80/20",
                "what's the 20% I need to know",
                "fast primer on",
                "crash course",
                "enough to get started",
                "working knowledge only",
                "don't need to be an expert",
                "just what I need to operate",
                "highest leverage concepts first",
                "pareto",
                "functional grounding",
            ],
        },
        "ration": {
            "distinctions": [
                {
                    "note": "ration = allocate coverage depth by a named situational score (subject contour, stakes, or any other); zoom = fixed exponential buckets",
                    "token": "zoom",
                },
                {
                    "note": "ration = allocate depth by a named score, leaving the low-scoring tail at minimal depth; grow = expand only where analysis explicitly demands "
                    "it",
                    "token": "grow",
                },
                {
                    "note": "ration = depth proportionate to a named score, minimal on the tail; full = uniform thorough coverage across all aspects",
                    "token": "full",
                },
                {
                    "note": "ration = allocates coverage depth by a named situational score (e.g. stakes = consequence × uncertainty); prime = ranks by learning leverage, "
                    "stops at functional competence",
                    "token": "prime",
                },
            ],
            "heuristics": [
                "allocate depth by a named score",
                "follow the contour",
                "where it's dense, go deep",
                "focus on the high-risk areas",
                "risk-proportionate depth",
                "where are the stakes highest",
                "consequence-weighted review",
                "spend depth where it matters, skim the rest",
                "what deserves the most scrutiny",
            ],
        },
        "skim": {
            "distinctions": [
                {
                    "note": "skim = light pass that may miss non-obvious issues; gist = brief but complete",
                    "token": "gist",
                },
                {
                    "note": "skim = light pass over everything; prime = deliberate high-ROI selection with explicit threshold",
                    "token": "prime",
                },
            ],
            "heuristics": [
                "light review",
                "quick pass",
                "spot check",
                "just flag obvious problems",
                "surface-level look",
                "sanity check",
                "quick skim",
            ],
        },
        "zoom": {
            "distinctions": [
                {
                    "note": "zoom = resolution adapts to span magnitude; full = uniform thorough coverage at consistent grain",
                    "token": "full",
                },
                {
                    "note": "zoom = grain scales with span in both directions; max = fine grain everywhere regardless of span",
                    "token": "max",
                },
                {
                    "note": "zoom = interval size scales with span; grow = depth expands only where analysis explicitly demands it",
                    "token": "grow",
                },
                {
                    "note": "zoom (completeness) = scale bucket size to span magnitude; ladder (method) = move between named abstraction levels around a focal point",
                    "token": "ladder",
                },
                {
                    "note": "zoom = control depth of coverage; navigate = orient output around current position and goal-relative moves, regardless of depth",
                    "token": "navigate",
                },
                {
                    "note": "zoom = fixed exponential buckets; ration = allocate coverage depth by a named situational score (subject contour, stakes, or any other)",
                    "token": "ration",
                },
            ],
            "heuristics": [
                "appropriate granularity",
                "at the right level of detail for the range",
                "bucket by order of magnitude",
                "proportional resolution",
                "bucket by magnitude",
                "coarser as it gets larger",
                "finer as it gets smaller",
                "fine grain for small spans",
                "group at natural intervals",
                "scale the detail to the span",
                "log scale grouping",
                "span the full range",
                "from smallest to largest",
                "cover every level of scale",
            ],
        },
    },
    "directional": {
        "bog": {
            "distinctions": [
                {
                    "note": "bog = full horizontal span (reflective + acting); rog = reflective pole only",
                    "token": "rog",
                },
                {
                    "note": "bog = full horizontal span (reflective + acting); ong = acting pole only",
                    "token": "ong",
                },
            ],
            "heuristics": [
                "examine what it means AND tell me what to do about it",
                "both the structural examination and the actions",
                "understand it structurally while also acting on that understanding",
                "analysis and actions both",
                "give me the meaning and the moves",
            ],
        },
        "dig": {
            "distinctions": [
                {
                    "note": "dig = stay concrete and grounded; fog = orient toward the abstract principle",
                    "token": "fog",
                },
                {
                    "note": "dig = leans toward concrete detail and may illustrate; exhibit = states what the input settles and leaves the rest open",
                    "token": "exhibit",
                },
            ],
            "heuristics": [
                "be concrete",
                "give me specific examples",
                "show me an actual case",
                "not abstract — real examples",
                "ground this in reality",
                "practical examples only",
                "make it tangible",
                "I need specifics not theory",
            ],
        },
        "dip bog": {
            "distinctions": [
                {
                    "note": "dip bog = concrete + full horizontal orientation together; dig = concrete pole only",
                    "token": "dig",
                },
                {
                    "note": "dip bog = concrete anchoring with full horizontal orientation; bog = horizontal span without concrete anchoring",
                    "token": "bog",
                },
            ],
            "heuristics": [
                "concrete grounding with structural and action orientation",
                "ground it in examples and orient toward both structure and action",
                "real examples shaping both what it reveals and what to do",
                "grounded in specifics, oriented toward structure and action",
                "specific examples, oriented toward both what they reveal and what to do",
            ],
        },
        "dip ong": {
            "distinctions": [
                {
                    "note": "dip ong = concrete + acting orientation together; dig = concrete pole only",
                    "token": "dig",
                },
                {
                    "note": "dip ong = concrete anchoring with acting orientation; ong = acting pole without concrete anchoring",
                    "token": "ong",
                },
            ],
            "heuristics": [
                "concrete examples with action orientation",
                "ground it in specifics and orient toward what to do",
                "practical examples with actions",
                "real cases with actionable direction",
                "specific cases, oriented toward what to do next",
            ],
        },
        "dip rog": {
            "distinctions": [
                {
                    "note": "dip rog = concrete + structural orientation together; dig = concrete pole only",
                    "token": "dig",
                },
                {
                    "note": "dip rog = concrete anchoring with structural orientation; rog = structural pole without concrete anchoring",
                    "token": "rog",
                },
            ],
            "heuristics": [
                "concrete examples with structural orientation",
                "ground it in specifics and orient toward its structure",
                "specifics and what their structure reveals",
                "specific example oriented toward structural patterns",
                "real cases, oriented toward what their structure reveals",
            ],
        },
        "fig": {
            "distinctions": [
                {
                    "note": "fig = full vertical span (abstract + concrete); fog = abstract pole only",
                    "token": "fog",
                },
                {
                    "note": "fig = full vertical span (abstract + concrete); dig = concrete pole only",
                    "token": "dig",
                },
            ],
            "heuristics": [
                "address both the principle and the specifics",
                "give me the concept and the grounded examples",
                "both the theory and the concrete reality",
                "be abstract and concrete",
                "cover the full range from general to specific",
            ],
        },
        "fip bog": {
            "distinctions": [
                {
                    "note": "fip bog = full vertical + full horizontal orientation (all 4 directions); fig = vertical span only",
                    "token": "fig",
                },
                {
                    "note": "fip bog = vertical span combined with full horizontal orientation; bog = horizontal span without vertical span",
                    "token": "bog",
                },
            ],
            "heuristics": [
                "full vertical and horizontal orientation",
                "abstract and concrete, structural and acting",
                "all four compass directions at once",
                "span abstract to concrete while orienting toward structure and action",
                "cover the full range and orient toward both what it reveals and what to do",
            ],
        },
        "fip ong": {
            "distinctions": [
                {
                    "note": "fip ong = vertical span + acting orientation together; fig = vertical span only",
                    "token": "fig",
                },
                {
                    "note": "fip ong = vertical span with acting orientation; ong = acting pole without vertical span",
                    "token": "ong",
                },
            ],
            "heuristics": [
                "abstract and concrete with action orientation",
                "span abstract to concrete and orient toward action",
                "both levels of abstraction, shaped toward what to do",
                "span abstract to concrete, orienting toward actions",
                "cover the full range of abstraction, oriented toward what to do",
            ],
        },
        "fip rog": {
            "distinctions": [
                {
                    "note": "fip rog = vertical span + structural orientation together; fig = vertical span only",
                    "token": "fig",
                },
                {
                    "note": "fip rog = vertical span with structural orientation; rog = structural pole without vertical span",
                    "token": "rog",
                },
            ],
            "heuristics": [
                "abstract and concrete with structural orientation",
                "span abstract to concrete and orient toward structure",
                "both levels of abstraction, shaped by what the structure reveals",
                "span abstract to concrete, orienting toward structural meaning",
                "cover the full range of abstraction, oriented toward what the structure reveals",
            ],
        },
        "fly bog": {
            "distinctions": [
                {
                    "note": "fly bog = abstract + full horizontal orientation together; fog = abstract pole only",
                    "token": "fog",
                },
                {
                    "note": "fly bog = abstract anchoring with full horizontal orientation; bog = horizontal span without abstract anchoring",
                    "token": "bog",
                },
            ],
            "heuristics": [
                "abstract grounding with structural and action orientation",
                "big picture anchoring, orienting toward both structure and action",
                "principles shaping both what they reveal and what to do",
                "abstract anchoring, oriented toward structure and action",
                "big picture framing, oriented toward both what it reveals and what to do",
            ],
        },
        "fly ong": {
            "distinctions": [
                {
                    "note": "fly ong = abstract + acting orientation together; fog = abstract pole only",
                    "token": "fog",
                },
                {
                    "note": "fly ong = abstract anchoring with acting orientation; ong = acting pole without abstract anchoring",
                    "token": "ong",
                },
            ],
            "heuristics": [
                "abstract grounding with action orientation",
                "big picture anchoring, oriented toward action",
                "principles shaping what to do",
                "big picture anchoring with action orientation",
                "high-level framing, oriented toward what to do",
            ],
        },
        "fly rog": {
            "distinctions": [
                {
                    "note": "fly rog = abstract + structural orientation together; fog = abstract pole only",
                    "token": "fog",
                },
                {
                    "note": "fly rog = abstract anchoring with structural orientation; rog = structural pole without abstract anchoring",
                    "token": "rog",
                },
            ],
            "heuristics": [
                "abstract grounding with structural orientation",
                "big picture anchoring, oriented toward structure",
                "principles shaping what the structure reveals",
                "big picture anchoring with structural orientation",
                "high-level framing, oriented toward what the structure reveals",
            ],
        },
        "fog": {
            "distinctions": [
                {
                    "note": "fog = orient toward the abstract and general; dig = stay concrete and grounded",
                    "token": "dig",
                },
                {
                    "note": "fog = push an existing response toward the abstract/general; scope:mean = focus the entire response on conceptual framing before evaluation or "
                    "action",
                    "token": "mean",
                },
                {
                    "note": "fog = push toward the abstract; rog = push toward the structural and reflective dimension",
                    "token": "rog",
                },
                {
                    "note": "fog = push the whole response toward the abstract; ladder (method) = actively traverse both directions within the response",
                    "token": "ladder",
                },
                {
                    "note": "fog = orient the response toward the abstract; navigate (method) = model the user's position in a space and name reachable next moves",
                    "token": "navigate",
                },
            ],
            "heuristics": [
                "step back and tell me the general principle",
                "abstract away from the details",
                "what does this reveal more broadly",
                "what's the big picture here",
                "what underlying pattern do these cases share",
                "zoom out",
                "what's the broader implication",
            ],
        },
        "jog": {
            "distinctions": [],
            "heuristics": [
                "no directional preference",
                "null direction",
                "no compass push",
                "balanced response without leaning toward structure or action",
                "don't push it in any compass direction",
            ],
        },
        "ong": {
            "distinctions": [
                {
                    "note": "ong = acting/extending pole (right); rog = reflective/structural pole (left)",
                    "token": "rog",
                },
                {
                    "note": "ong = directional push toward action and extension; form:actions = structure the output as a list of concrete tasks without directional "
                    "orientation",
                    "token": "actions",
                },
            ],
            "heuristics": [
                "what actions should I take and what comes next after each",
                "give me the actions with follow-on steps",
                "what do I do and what's the next step after that",
                "next steps and their extensions",
                "orient toward acting and what comes after each action",
            ],
        },
        "rog": {
            "distinctions": [
                {
                    "note": "rog = reflective/structural pole (left); ong = acting/extending pole (right)",
                    "token": "ong",
                },
                {
                    "note": "rog = push toward the structural and reflective dimension; fog = push toward the abstract",
                    "token": "fog",
                },
                {
                    "note": "rog = directional push toward structural examination and what it reveals; scope:struct = focus the topic on internal arrangement and dependencies",
                    "token": "struct",
                },
                {
                    "note": "rog = directional orientation toward structure and reflection; method:analysis = decompose into components as a reasoning procedure",
                    "token": "analysis",
                },
            ],
            "heuristics": [
                "describe the structure and what it reveals",
                "how is it organised and what does that reveal",
                "walk me through the structure and reflect on the implications",
                "what does the organisation tell us",
                "orient toward structural examination and what it implies",
            ],
        },
    },
    "form": {
        "actions": {
            "distinctions": [
                {
                    "note": "checklist = imperative checkbox items designed to be ticked off; actions = broader action-structured output including tasks, steps, and next moves",
                    "token": "checklist",
                },
                {
                    "note": "walkthrough = guided sequential narration; actions = direct action list without guided narration",
                    "token": "walkthrough",
                },
                {
                    "note": "form:actions = structure the output as a list of concrete tasks without directional orientation; ong = directional push toward action and extension",
                    "token": "ong",
                },
            ],
            "heuristics": [
                "give me actions",
                "what do I actually do",
                "concrete steps",
                "action items",
                "what are my next actions",
                "just the actions",
                "tasks to do",
                "list of actions",
            ],
        },
        "activities": {
            "distinctions": [
                {
                    "note": "facilitate = overall facilitation plan with session goals and participation mechanics; activities = segment-by-segment content of what to do and "
                    "when",
                    "token": "facilitate",
                }
            ],
            "heuristics": [
                "what activities should we do",
                "activities for each block",
                "session activities",
                "design sprint activities",
                "what happens in each segment",
                "activities list for the workshop",
            ],
        },
        "axiom": {
            "distinctions": [
                {
                    "note": "ontology = introduces the symbols (what exists); axiom = constrains which interpretations of those symbols are admissible (what must hold)",
                    "token": "ontology",
                },
                {
                    "note": "formal (channel) = governs notation style; axiom (form) = governs content structure — what constraints are named and what each rules out",
                    "token": "formal",
                },
            ],
            "heuristics": [
                "what must always be true",
                "what invariants hold",
                "name the constraints over this model",
                "what rules out invalid interpretations",
                "axioms for this domain",
                "what assumptions does this theory make",
                "necessary truths over the vocabulary",
                "what is ruled out by each constraint",
            ],
        },
        "bullets": {
            "distinctions": [
                {
                    "note": "checklist = imperative action items designed to be ticked off; bullets = general bullet-point organization, not necessarily imperative",
                    "token": "checklist",
                },
                {
                    "note": "bullets = brief bullet items; cards = richer discrete units each with a heading and short body",
                    "token": "cards",
                },
                {
                    "note": "bullets = list items read in sequence; reference = each unit carries a lookup label so a reader can jump to one without reading the others",
                    "token": "reference",
                },
                {
                    "note": "bullets = flat list, no heading per item; slides = titled slide units each with a bounded bullet body",
                    "token": "slides",
                },
            ],
            "heuristics": [
                "bullet points",
                "use bullets",
                "bulleted list",
                "as bullet points",
                "short bullets",
                "list format with bullets",
                "no paragraphs, just bullets",
            ],
        },
        "cards": {
            "distinctions": [
                {
                    "note": "bullets = brief bullet items; cards = richer discrete units each with a heading and short body",
                    "token": "bullets",
                },
                {
                    "note": "cards = discrete units chosen for presentation; reference = units arranged specifically for direct retrieval, ordered or grouped so a specific one is "
                    "findable by its label",
                    "token": "reference",
                },
                {
                    "note": "cards = discrete headed items; table = columnar grid layout",
                    "token": "table",
                },
                {
                    "note": "cards = discrete units with headings and prose body, no point limit; slides = each unit has a title and exactly two to four bullet points",
                    "token": "slides",
                },
            ],
            "heuristics": [
                "cards",
                "card layout",
                "each item as a card",
                "discrete cards",
                "card format",
                "organize as cards",
                "section cards with headings",
            ],
        },
        "case": {
            "distinctions": [
                {
                    "note": "indirect = softer narrative reasoning that converges on a point; case = structured argument with explicit evidence, alternatives, and objection handling "
                    "before the recommendation",
                    "token": "indirect",
                },
                {
                    "note": "case (form) = narrative that builds to a recommendation; argue (method) = expose the logical structure of claims and their supports",
                    "token": "argue",
                },
                {
                    "note": "case = builds evidence and objection handling toward a recommendation; ibis = records options and arguments and ends on what is still open, with no "
                    "recommendation",
                    "token": "ibis",
                },
            ],
            "heuristics": [
                "build the case",
                "lay out the argument before the recommendation",
                "walk through the evidence first",
                "structured argument",
                "present the case",
                "evidence then conclusion",
                "case for X",
                "defend a judgment",
                "explain why this works or doesn't",
                "argue for your assessment",
            ],
        },
        "chart": {
            "distinctions": [
                {
                    "note": "diagram = structural/relational Mermaid output (nodes and edges); chart = data visualization with quantities encoded spatially",
                    "token": "diagram",
                },
                {
                    "note": "table = data in rows/columns (text positions); chart = data encoded spatially via position, size, color, or motion",
                    "token": "table",
                },
                {
                    "note": "visual (method) = spatial framing of ideas regardless of output format; chart (form) = data artifact with spatial encoding",
                    "token": "visual",
                },
                {
                    "note": "chart = quantities encoded by position, size or color with the data values embedded; wardley = components placed by value-chain visibility and "
                    "evolution stage",
                    "token": "wardley",
                },
            ],
            "heuristics": [
                "show this as a chart",
                "visualize the data",
                "data visualization",
                "plot this",
                "graph this data",
                "bar chart",
                "line chart",
                "scatter plot",
                "heatmap",
                "animated chart",
                "motion chart",
                "show how this changes over time visually",
                "visualize the relationships between these numbers",
            ],
        },
        "checklist": {
            "distinctions": [
                {
                    "note": "actions = general action-structured output; checklist = specifically checkbox-style imperative items designed to be ticked off",
                    "token": "actions",
                },
                {
                    "note": "checklist = imperative tasks with no observation or fallback; runbook = each step carries its expected observation and fallback",
                    "token": "runbook",
                },
                {
                    "note": "checklist = qualitative pass/fail items; scorecard = data-driven metrics with targets and status",
                    "token": "scorecard",
                },
                {
                    "note": "checklist = verifiable action items to tick off; template = labeled slots to fill in, producing a completed artifact",
                    "token": "template",
                },
                {
                    "note": "checklist = imperative action items designed to be ticked off; bullets = general bullet-point organization, not necessarily imperative",
                    "token": "bullets",
                },
                {
                    "note": "checklist = imperative items to complete; test = cases pairing conditions with their outcome",
                    "token": "test",
                },
            ],
            "heuristics": [
                "checklist",
                "give me a checklist",
                "checkbox list",
                "actionable checklist",
                "checkboxes",
                "items to check off",
                "pre-flight checklist",
            ],
        },
        "cocreate": {
            "distinctions": [
                {
                    "note": "variants = present a choice of distinct designs; cocreate = iterative process with decision points and alignment checks",
                    "token": "variants",
                },
                {
                    "note": "cocreate = drives toward a finished shared artifact, resolving all open elements within the exchange; interactive = names a current state and "
                    "available inputs, ends with a prompt naming at least one input, and withholds causal claims (input → state) until the user acts",
                    "token": "interactive",
                },
            ],
            "heuristics": [
                "work through incrementally",
                "with decision points",
                "iterative design",
                "let's build this together step by step",
                "pause for my input before continuing",
                "collaborative design session",
                "check with me before each major decision",
                "co-design with checkpoints",
                "start a live server",
                "open in browser as we go",
            ],
        },
        "commit": {
            "distinctions": [
                {
                    "note": "log = dated work log entry with bullet updates; commit = short type/scope header format for version control",
                    "token": "log",
                }
            ],
            "heuristics": [
                "write a commit message",
                "commit message for this",
                "conventional commit",
                "git commit message",
                "commit message",
                "type: scope format",
            ],
        },
        "contextualise": {
            "distinctions": [
                {
                    "note": "merge = combine multiple sources into one coherent whole; contextualise = package existing content with full context for another LLM to act on "
                    "it",
                    "token": "merge",
                },
                {
                    "note": "pull extracts a subset from source material; contextualise packages that extracted content with all context a downstream model needs — they "
                    "compose naturally",
                    "token": "pull",
                },
            ],
            "heuristics": [
                "pass this to another model",
                "use this as context for",
                "prepare for downstream processing",
                "make this self-contained for an LLM",
                "include all necessary context",
                "so I can feed this to",
            ],
        },
        "coupling": {
            "distinctions": [
                {
                    "note": "coupling (form) = output structured as a coupling map; snag/mesh (method) = analytical lens for finding or resolving coupling",
                    "token": "snag",
                },
                {
                    "note": "coupling = maps which components are joined at a seam and what crosses the boundary; ontology = defines concepts and relations across a whole "
                    "domain, not just boundaries",
                    "token": "ontology",
                },
            ],
            "heuristics": [
                "coupling map",
                "map out the coupling",
                "show the seams between",
                "show what crosses the boundary",
                "coupling diagram",
                "what is joined at the interface",
                "where do these components couple",
            ],
        },
        "dialogue": {
            "distinctions": [
                {
                    "note": "dialogue = turns assigned to named speakers; ibis = contributions typed by their role in the deliberation, whoever made them",
                    "token": "ibis",
                },
                {
                    "note": "dialogue = turns assigned to named speakers; storyboard = content assigned to observable visual moments",
                    "token": "storyboard",
                },
            ],
            "heuristics": [
                "write this as a dialogue",
                "script the conversation",
                "back and forth between two speakers",
                "turn this into a conversation",
                "role-play the exchange",
                "who says what",
                "write the dialogue between",
            ],
        },
        "direct": {
            "distinctions": [
                {
                    "note": "indirect = background first, conclusion last; direct = main point first, supporting detail after",
                    "token": "indirect",
                }
            ],
            "heuristics": [
                "lead with the answer",
                "bottom line up front",
                "BLUF",
                "give me the conclusion first",
                "direct response",
                "state the recommendation first",
                "don't bury the lede",
                "give a verdict first",
                "is this good, then why",
            ],
        },
        "elicit": {
            "distinctions": [
                {
                    "note": "elicit = addresses the administrator with instructions (ask, listen for, record); questions = bare list addressed to no one in particular",
                    "token": "questions",
                },
                {
                    "note": "elicit = information-gathering instrument with per-section holder instructions; facilitate = session management plan with agenda, timing, and "
                    "participation cues",
                    "token": "facilitate",
                },
                {
                    "note": "elicit = instructions to the holder (ask, listen for, record), whether as a standalone instrument or within a live process; socratic = LLM asks the "
                    "user questions interactively to surface their thinking",
                    "token": "socratic",
                },
            ],
            "heuristics": [
                "interview guide",
                "facilitator document",
                "discovery script",
                "user research protocol",
                "survey with context",
                "what to ask and listen for",
                "questions for a holder to administer",
            ],
        },
        "facilitate": {
            "distinctions": [
                {
                    "note": "walkthrough = linear narrated steps through a process; facilitate = session structure with participation cues and facilitation agenda",
                    "token": "walkthrough",
                },
                {
                    "note": "activities = segment-level content of what to do; facilitate = overall facilitation structure with goals and participation mechanics",
                    "token": "activities",
                },
                {
                    "note": "facilitate = session management plan with agenda, timing, and participation cues; elicit = information-gathering instrument with per-section "
                    "holder instructions",
                    "token": "elicit",
                },
            ],
            "heuristics": [
                "facilitate a X",
                "run a retrospective",
                "workshop planning",
                "design a workshop agenda",
                "plan a team meeting",
                "create a facilitation guide",
                "structure a working session",
                "meeting agenda with facilitation notes",
            ],
        },
        "faq": {
            "distinctions": [
                {
                    "note": "questions = response IS a list of questions to investigate (no answers); faq = questions paired with their answers as a reference artifact",
                    "token": "questions",
                }
            ],
            "heuristics": [
                "FAQ format",
                "as a FAQ",
                "Q and A format",
                "frequently asked questions",
                "questions and answers",
                "write as Q&A",
                "question headings with answers below",
            ],
        },
        "formats": {
            "distinctions": [
                {
                    "note": "table = present content as a columnar grid; formats = the response IS about document types and their suitability",
                    "token": "table",
                }
            ],
            "heuristics": [
                "what format should I use",
                "what template fits",
                "which document type",
                "writing format options",
                "what structure should this take",
                "what are the format options",
                "format comparison",
            ],
        },
        "ghost": {
            "distinctions": [
                {
                    "note": "log = dated work log entry for reference; ghost = workflow execution trace showing actions and their results",
                    "token": "log",
                },
                {
                    "note": "walkthrough = guided sequential narration of a process; ghost = trace of autonomous actions actually performed",
                    "token": "walkthrough",
                },
                {
                    "note": "mark = method for capturing checkpoint evidence during a process; ghost = form for structuring output as workflow execution trace",
                    "token": "mark",
                },
                {
                    "note": "demo (channel) = the action-and-result pair IS the deliverable, an evidence artifact requiring no execution by the reader; ghost (form) = the "
                    "action-and-result trace is how the response is structured. demo already requires action plus captured result as literal text, so pairing them adds "
                    "little",
                    "token": "demo",
                },
                {
                    "note": "ghost = execution trace of autonomous actions and results; snap = save state structured for future resumption or handoff",
                    "token": "snap",
                },
                {
                    "note": "ghost = autonomous action trace with observed results; stage = named-state sequence with explicit transition artifacts",
                    "token": "stage",
                },
                {
                    "note": "ghost = workflow execution trace of actions and results; storyboard = pre-structured narrative arc across observable scenes",
                    "token": "storyboard",
                },
            ],
            "heuristics": [
                "show me what you did",
                "execution trace",
                "workflow trace",
                "action log with results",
                "what actions were taken and what happened",
                "trace of work performed",
                "autonomous workflow execution",
            ],
        },
        "ibis": {
            "distinctions": [
                {
                    "note": "argue (method) = structure the reasoning as claims, premises, warrants and rebuttals toward a position; ibis (form) = record a deliberation as typed "
                    "Question, Idea, Pro and Con nodes without choosing among the Ideas",
                    "token": "argue",
                },
                {
                    "note": "dialogue = turns assigned to named speakers; ibis = contributions typed by their role in the deliberation, whoever made them",
                    "token": "dialogue",
                },
                {
                    "note": "taxonomy = classification of things by type and distinguishing attribute; ibis = map of a deliberation, organized by what answers or supports what",
                    "token": "taxonomy",
                },
                {
                    "note": "case = builds evidence and objection handling toward a recommendation; ibis = records options and arguments and ends on what is still open, with no "
                    "recommendation",
                    "token": "case",
                },
                {
                    "note": "pin (method) = tie each claim about the subject to a quoted observation and label it observed, inferred or hypothesized; ibis (form) = the shape of a "
                    "deliberation as typed nodes and parent relations. Use both to see which nodes the subject states and which are inferred",
                    "token": "pin",
                },
                {
                    "note": "max (completeness) = every distinct question, option, support and objection gets a node, omissions are errors; ibis (form) = the shape of the map. Use "
                    "max for a map of every distinct argument, or gist for a compact one",
                    "token": "max",
                },
            ],
            "heuristics": [
                "map this discussion",
                "dialogue mapping",
                "issue map",
                "capture the debate as questions, options, and arguments",
                "what are the open questions and the options for each",
                "pros and cons under each option without deciding",
                "turn this meeting transcript into a decision map",
                "IBIS",
            ],
        },
        "indirect": {
            "distinctions": [
                {
                    "note": "direct = conclusion first, supporting detail after; indirect = reasoning first, conclusion last",
                    "token": "direct",
                },
                {
                    "note": "case = structured argument with explicit evidence and objection handling; indirect = softer narrative reasoning that converges on a bottom-line "
                    "point",
                    "token": "case",
                },
                {
                    "note": "indirect = form that puts reasoning before the conclusion; sense = method that holds impression before decomposition, without necessarily resolving",
                    "token": "sense",
                },
            ],
            "heuristics": [
                "walk me through the reasoning first",
                "build up to the recommendation",
                "show your thinking before the conclusion",
                "give me the context before the answer",
                "reasoning before conclusion",
            ],
        },
        "interactive": {
            "distinctions": [
                {
                    "note": "cocreate = drives toward a finished shared artifact, resolving all open elements within the exchange; interactive = names a current state and "
                    "available inputs, ends with a prompt naming at least one input, and withholds causal claims (input → state) until the user acts",
                    "token": "cocreate",
                },
                {
                    "note": "socratic = LLM drives by questioning the user to surface their existing reasoning; interactive = response names a current state and available "
                    "inputs, ends with a prompt naming an input, and withholds causal claims (input → state) — the exchange continues when the user acts",
                    "token": "socratic",
                },
                {
                    "note": "interactive = names a current state and available inputs and ends with a prompt, with no step structure; runbook = fixes the step structure of "
                    "action, expected observation and fallback and, when the operator is the requester, paces one step at a time",
                    "token": "runbook",
                },
            ],
            "heuristics": [
                "interactively",
                "make it interactive",
                "interactive mode",
                "pause for my response",
                "wait for me before continuing",
                "one step at a time with my input",
                "interactive session",
                "teach me interactively",
                "don't continue until I respond",
                "multi-turn",
                "step by step with my input",
            ],
        },
        "log": {
            "distinctions": [
                {
                    "note": "walkthrough = guided sequential narration; log = concise dated entry format for archival and reference",
                    "token": "walkthrough",
                },
                {
                    "note": "problem = gap statements of current vs desired state; log = work or research log entry",
                    "token": "problem",
                },
                {
                    "note": "log = dated work log entry with bullet updates; commit = short type/scope header format for version control",
                    "token": "commit",
                },
                {
                    "note": "log = dated work log entry for reference; ghost = workflow execution trace showing actions and their results",
                    "token": "ghost",
                },
                {
                    "note": "log = narrative record of what happened; snap = forward-oriented state snapshot for resumption",
                    "token": "snap",
                },
                {
                    "note": "log = chronological work record; storyboard = designed presentational sequence with Scene/Narration structure",
                    "token": "storyboard",
                },
                {
                    "note": "log (form) = dated work-log entries; timeline (form) = temporal layout of stages",
                    "token": "timeline",
                },
            ],
            "heuristics": [
                "write this as a log entry",
                "work log",
                "research log",
                "log format",
                "dated entry",
                "journal entry",
                "log what we did",
                "write up as a log",
            ],
        },
        "loop": {
            "distinctions": [
                {
                    "note": "loop = a map of listed signed causal links with each closed cycle labeled reinforcing or balancing; balance = reasoning about the equilibrium between "
                    "opposing forces and where it fails",
                    "token": "balance",
                },
                {
                    "note": "loop = a map of listed signed causal links with each closed cycle labeled reinforcing or balancing; systemic = interacting whole with components, "
                    "boundaries, flows and feedback",
                    "token": "systemic",
                },
                {
                    "note": "loop = a map of listed signed causal links with each closed cycle labeled reinforcing or balancing; effects = trace the chain of consequences from an "
                    "initial cause",
                    "token": "effects",
                },
                {
                    "note": "loop = a map of listed signed causal links with each closed cycle labeled reinforcing or balancing; grove = how effects accumulate and compound through "
                    "mechanisms",
                    "token": "grove",
                },
            ],
            "heuristics": [
                "draw the causal loop diagram",
                "which loops reinforce and which balance",
                "vicious cycle or virtuous cycle",
                "does this link raise or lower the next variable",
                "where are the delays in the feedback structure",
            ],
        },
        "merge": {
            "distinctions": [
                {
                    "note": "contextualise = package with context for downstream LLM; merge = combine multiple sources into one coherent whole",
                    "token": "contextualise",
                }
            ],
            "heuristics": [
                "merge these",
                "combine into one",
                "consolidate",
                "synthesize these sources",
                "merge the content",
                "bring these together",
                "unify these documents",
                "integrate these into a single output",
            ],
        },
        "ontology": {
            "distinctions": [
                {
                    "note": "taxonomy = classifies instances into categories or types; ontology = defines the concepts that exist in a domain and the named relations between "
                    "them",
                    "token": "taxonomy",
                },
                {
                    "note": "coupling = maps which components are joined at a seam and what crosses the boundary; ontology = defines concepts and relations across a whole "
                    "domain, not just boundaries",
                    "token": "coupling",
                },
                {
                    "note": "ontology = introduces the symbols (what exists); axiom = constrains which interpretations of those symbols are admissible (what must hold)",
                    "token": "axiom",
                },
                {
                    "note": "ontology = state the concepts and relations that constitute the domain; gloss = map a whole system's structure for an external actor, identifying "
                    "key mechanisms, actors, and omissions",
                    "token": "gloss",
                },
            ],
            "heuristics": [
                "what concepts exist in this domain",
                "define the entities and their relationships",
                "map the concepts and how they relate",
                "what are the properties of each entity",
                "entity-relation model",
                "domain model",
                "concept map with named relations",
                "what relations hold between these things",
            ],
        },
        "prep": {
            "distinctions": [
                {
                    "note": "prep = design the experiment before running it; vet = review the results after running it",
                    "token": "vet",
                },
                {
                    "note": "experimental (method) = analytical lens of proposing experiments; prep (form) = output structured as an experiment write-up",
                    "token": "experimental",
                },
            ],
            "heuristics": [
                "design an experiment",
                "write up the experiment plan",
                "experiment design write-up",
                "hypothesis and method",
                "frame this as an experiment",
                "set up the test structure",
                "experiment write-up with expected outcomes",
                "plan my debugging experiment",
                "structure my debugging hypothesis and tests",
                "write up the debugging test plan",
            ],
        },
        "problem": {
            "distinctions": [
                {
                    "note": "log = work log entry for archival and reference; problem = gap statements of current vs desired state with no solutions",
                    "token": "log",
                },
                {
                    "note": "spike = one problem plus the research questions to answer; problem = gap statements only, no questions or plans",
                    "token": "spike",
                },
                {
                    "note": "questions = unknowns posed as questions; problem = gaps between current and desired state stated as facts",
                    "token": "questions",
                },
            ],
            "heuristics": [
                "problem statement",
                "frame the problem",
                "what problem are we solving",
                "organize this work into problems",
                "current state vs desired state",
                "file a bug report",
                "write this up as a bug",
                "bug report format",
                "steps to reproduce",
                "expected vs actual behavior",
            ],
        },
        "questions": {
            "distinctions": [
                {
                    "note": "problem = gaps between current and desired state stated as facts; questions = unknowns posed as questions",
                    "token": "problem",
                },
                {
                    "note": "socratic = LLM asks the USER questions interactively to surface their thinking; questions = response IS a question-list artifact the user takes "
                    "away",
                    "token": "socratic",
                },
                {
                    "note": "faq = questions paired with their answers as a reference artifact; questions = response IS a question-list without answers",
                    "token": "faq",
                },
                {
                    "note": "questions = bare list addressed to no one in particular; elicit = addresses the administrator with instructions (ask, listen for, record)",
                    "token": "elicit",
                },
            ],
            "heuristics": [
                "what questions should I ask",
                "give me questions to investigate",
                "what should I be asking about",
                "frame this as questions",
                "questions I should explore",
                "diagnostic questions for",
            ],
        },
        "quiz": {
            "distinctions": [
                {
                    "note": "socratic = question-led dialogue to surface user reasoning; quiz = test recall via question-then-answer structure",
                    "token": "socratic",
                }
            ],
            "heuristics": [
                "quiz me",
                "make a quiz",
                "quiz format",
                "questions before answers",
                "test my knowledge",
                "knowledge check",
                "quiz questions on",
                "multiple choice quiz",
            ],
        },
        "recipe": {
            "distinctions": [
                {
                    "note": "walkthrough = linear narrated steps without custom notation; recipe = structured recipe with a custom mini-language and notation key",
                    "token": "walkthrough",
                },
                {
                    "note": "recipe = steps in a custom notation with a key to read it; runbook = each step carries its expected observation and fallback",
                    "token": "runbook",
                },
                {
                    "note": "recipe = step-by-step procedural instructions; template = fill-in-the-blank artifact with labeled placeholders, not a sequence of steps",
                    "token": "template",
                },
            ],
            "heuristics": [
                "document as recipe",
                "structured setup guide with repeating patterns",
                "using a custom notation",
                "with a symbolic key",
                "repeating pattern I can express as a formula",
            ],
        },
        "reel": {
            "distinctions": [
                {
                    "note": "slides = static content units with no motion spec or timing; reel = ordered scenes with duration, element motion states, and curve tokens",
                    "token": "slides",
                },
                {
                    "note": "stage = semantic state identity established via transition artifacts; reel = temporal scene sequence with explicit duration and element motion",
                    "token": "stage",
                },
                {
                    "note": "timeline = time-based event layout for narration or history; reel = implementable animation spec with element motion states and curve tokens",
                    "token": "timeline",
                },
            ],
            "heuristics": [
                "make an animated introduction",
                "animated explainer for",
                "scene-by-scene animation spec",
                "build an animated short",
                "how each element enters and exits",
                "storyboard with motion curves",
                "animated alternative to a presentation",
                "produce a motion spec for",
            ],
        },
        "reference": {
            "distinctions": [
                {
                    "note": "bullets = list items read in sequence; reference = each unit carries a lookup label so a reader can jump to one without reading the others",
                    "token": "bullets",
                },
                {
                    "note": "cards = discrete units chosen for presentation; reference = units arranged specifically for direct retrieval, ordered or grouped so a specific one "
                    "is findable by its label",
                    "token": "cards",
                },
            ],
            "heuristics": [
                "reference",
                "quick reference",
                "quick-reference",
                "reference card",
                "look this up",
                "lookup table",
                "at a glance",
                "reference sheet",
                "handbook",
            ],
        },
        "runbook": {
            "distinctions": [
                {
                    "note": "runbook = a procedure for an operator to perform, each step naming the observation that shows it worked and the fallback; walkthrough = guided "
                    "narration that builds understanding of a process",
                    "token": "walkthrough",
                },
                {
                    "note": "runbook = fixes the step structure of action, expected observation and fallback and, when the operator is the requester, paces one step at a time; "
                    "interactive = names a current state and available inputs and ends with a prompt, with no step structure",
                    "token": "interactive",
                },
                {
                    "note": "runbook = each step carries its expected observation and fallback; checklist = imperative tasks with no observation or fallback",
                    "token": "checklist",
                },
                {
                    "note": "runbook = each step carries its expected observation and fallback; recipe = steps in a custom notation with a key to read it",
                    "token": "recipe",
                },
                {
                    "note": "runbook = the operator performs each step and reports what they observed; gate = blocks the next action until a tool-executed result satisfies a "
                    "stated condition",
                    "token": "gate",
                },
            ],
            "heuristics": [
                "runbook",
                "walk me through the steps",
                "I'll run it, you guide me",
                "playbook",
                "operator procedure",
                "I'll do the manual steps",
                "on-call steps",
                "tell me what I should see",
            ],
        },
        "scaffold": {
            "distinctions": [
                {
                    "note": "walkthrough = guided sequential steps through a known process; scaffold = pedagogical first-principles introduction that builds understanding",
                    "token": "walkthrough",
                },
                {
                    "note": "scaffold = builds understanding from first principles; template = produces a reusable artifact with labeled slots the reader fills in",
                    "token": "template",
                },
            ],
            "heuristics": [
                "learning-oriented explanation",
                "explain from scratch",
                "teach me this",
                "start from first principles",
                "build up my understanding",
            ],
        },
        "scorecard": {
            "distinctions": [
                {
                    "note": "scorecard = quantitative metrics with baseline/target/RAG; table = generic columnar grid",
                    "token": "table",
                },
                {
                    "note": "scorecard = data-driven metrics with targets and status; checklist = qualitative pass/fail items",
                    "token": "checklist",
                },
            ],
            "heuristics": [
                "scorecard",
                "KPI",
                "metrics dashboard",
                "baseline and target",
                "RAG status",
                "red amber green",
                "progress metrics",
                "stakeholder reporting",
                "what to measure",
                "track progress",
                "balanced scorecard",
                "metrics with targets",
            ],
        },
        "slides": {
            "distinctions": [
                {
                    "note": "cards = discrete units with headings and prose body, no point limit; slides = each unit has a title and exactly two to four bullet points",
                    "token": "cards",
                },
                {
                    "note": "bullets = flat list, no heading per item; slides = titled slide units each with a bounded bullet body",
                    "token": "bullets",
                },
                {
                    "note": "table = rows/columns structure; slides = titled slide units",
                    "token": "table",
                },
                {
                    "note": "slides = static content units with no motion spec or timing; reel = ordered scenes with duration, element motion states, and curve tokens",
                    "token": "reel",
                },
                {
                    "note": "slides = discrete slide units, no transition artifacts required; stage = named states with explicit transition artifacts",
                    "token": "stage",
                },
            ],
            "heuristics": [
                "slide deck",
                "slides",
                "presentation",
                "make slides",
                "create a deck",
                "slide format",
                "powerpoint format",
                "keynote format",
            ],
        },
        "snap": {
            "distinctions": [
                {
                    "note": "ghost = execution trace of autonomous actions and results; snap = save state structured for future resumption or handoff",
                    "token": "ghost",
                },
                {
                    "note": "log = narrative record of what happened; snap = forward-oriented state snapshot for resumption",
                    "token": "log",
                },
                {
                    "note": "mark (method) = capture checkpoint evidence during execution; snap (form) = structure output as a resumable state artifact",
                    "token": "mark",
                },
                {
                    "note": "snap (form) = one-time state snapshot for resumption; ledger (channel) = continuously-maintained categorized record that grows across turns",
                    "token": "ledger",
                },
                {
                    "note": "snap (form) = structure content as a save-state artifact; store (channel) = deliver output to durable storage — they compose naturally",
                    "token": "store",
                },
            ],
            "heuristics": [
                "save where we are",
                "checkpoint the work",
                "make this resumable",
                "save state so we can continue later",
                "handoff document",
                "what do I need to pick this up again",
                "save progress",
                "create a save file",
                "durable record for resumption",
                "so the next session can continue",
            ],
        },
        "socratic": {
            "distinctions": [
                {
                    "note": "questions = response IS a question-list artifact the user takes away; socratic = LLM asks the USER questions interactively to surface their thinking",
                    "token": "questions",
                },
                {
                    "note": "quiz = test recall via question-then-answer structure; socratic = question-led dialogue to surface reasoning",
                    "token": "quiz",
                },
                {
                    "note": "socratic = LLM asks the user questions interactively to surface their thinking; elicit = instructions to the holder (ask, listen for, record), "
                    "whether as a standalone instrument or within a live process",
                    "token": "elicit",
                },
                {
                    "note": "socratic = LLM drives by questioning the user to surface their existing reasoning; interactive = response names a current state and available "
                    "inputs, ends with a prompt naming an input, and withholds causal claims (input → state) — the exchange continues when the user acts",
                    "token": "interactive",
                },
            ],
            "heuristics": [
                "ask me questions",
                "help me think through",
                "challenge my assumptions with questions",
                "Socratic dialogue",
                "probe my thinking",
                "question me as we work through this",
                "help me reason this out",
            ],
        },
        "spike": {
            "distinctions": [
                {
                    "note": "problem = gap statements only, no questions or plans; spike = one problem plus the research questions to answer",
                    "token": "problem",
                },
                {
                    "note": "story = user-facing value statement with acceptance criteria; spike = research question artifact focused on unknowns",
                    "token": "story",
                },
            ],
            "heuristics": [
                "should we adopt X?",
                "spike on Y",
                "investigation backlog item",
                "write a research ticket",
                "time-boxed investigation",
                "what do we need to learn before deciding",
                "evaluate whether to build X",
                "technical investigation document",
            ],
        },
        "stage": {
            "distinctions": [
                {
                    "note": "walkthrough = sequential steps toward a goal, no named-state structure or transition artifacts; stage = named states with explicit transition artifacts",
                    "token": "walkthrough",
                },
                {
                    "note": "timeline = temporal layout of events or milestones at fixed points in time; stage = named states with explicit transition artifacts between them",
                    "token": "timeline",
                },
                {
                    "note": "slides = discrete slide units, no transition artifacts required; stage = named states with explicit transition artifacts",
                    "token": "slides",
                },
                {
                    "note": "ghost = autonomous action trace with observed results; stage = named-state sequence with explicit transition artifacts",
                    "token": "ghost",
                },
                {
                    "note": "flow = linear ordering of steps without structurally distinct transition artifacts; stage = named states where each transition is a separate artifact "
                    "naming its source and target",
                    "token": "flow",
                },
                {
                    "note": "stage = semantic state identity established via transition artifacts; reel = temporal scene sequence with explicit duration and element motion",
                    "token": "reel",
                },
            ],
            "heuristics": [
                "state machine",
                "state transitions with timing",
                "define the lifecycle phases",
                "named phases with entry and exit",
                "lifecycle diagram",
                "protocol states",
                "named states with transitions",
                "temporal states",
                "phase diagram",
                "document the states and transitions",
            ],
        },
        "story": {
            "distinctions": [
                {
                    "note": "spike = research question artifact focused on unknowns; story = user-facing value statement with acceptance criteria",
                    "token": "spike",
                }
            ],
            "heuristics": [
                "user story",
                "write as a user story",
                "as a user I want",
                "story format",
                "user story for this feature",
                "backlog user story",
                "story card",
            ],
        },
        "storyboard": {
            "distinctions": [
                {
                    "note": "ghost = workflow execution trace of actions and results; storyboard = pre-structured narrative arc across observable scenes",
                    "token": "ghost",
                },
                {
                    "note": "dialogue = turns assigned to named speakers; storyboard = content assigned to observable visual moments",
                    "token": "dialogue",
                },
                {
                    "note": "log = chronological work record; storyboard = designed presentational sequence with Scene/Narration structure",
                    "token": "log",
                },
            ],
            "heuristics": [
                "walk me through",
                "panel by panel",
                "scene by scene",
                "show the sequence",
                "frame by frame",
                "storyboard this",
                "visual walkthrough",
            ],
        },
        "table": {
            "distinctions": [
                {
                    "note": "cards = discrete headed items; table = columnar grid layout",
                    "token": "cards",
                },
                {
                    "note": "table = generic grid; scorecard = quantitative metrics with baseline/target/RAG status",
                    "token": "scorecard",
                },
                {
                    "note": "table = data in rows/columns (text positions); chart = data encoded spatially via position, size, color, or motion",
                    "token": "chart",
                },
                {
                    "note": "table = present content as a columnar grid; formats = the response IS about document types and their suitability",
                    "token": "formats",
                },
                {
                    "note": "table = rows/columns structure; slides = titled slide units",
                    "token": "slides",
                },
                {
                    "note": "table = flat columnar comparison; taxonomy = type hierarchy with defined relationships and distinguishing attributes",
                    "token": "taxonomy",
                },
                {
                    "note": "table = tabular grid for structured multi-attribute comparison; twin = layout form for direct comparison",
                    "token": "twin",
                },
                {
                    "note": "table = rows and columns; test = each case kept whole and comparable across versions, and may take table shape",
                    "token": "test",
                },
            ],
            "heuristics": [
                "table format",
                "present as a table",
                "markdown table",
                "tabular comparison",
                "show in a table",
                "grid format",
                "as a table",
                "column-row layout",
            ],
        },
        "taxonomy": {
            "distinctions": [
                {
                    "note": "table = flat columnar comparison; taxonomy = type hierarchy with defined relationships and distinguishing attributes",
                    "token": "table",
                },
                {
                    "note": "taxonomy = classification of things by type and distinguishing attribute; ibis = map of a deliberation, organized by what answers or supports what",
                    "token": "ibis",
                },
                {
                    "note": "taxonomy = classifies instances into categories or types; ontology = defines the concepts that exist in a domain and the named relations between "
                    "them",
                    "token": "ontology",
                },
            ],
            "heuristics": [
                "classify all types of X",
                "what kinds of Y exist",
                "type hierarchy",
                "give me a classification scheme",
                "create a categorization framework",
                "build a taxonomy of",
                "how do these things relate in a hierarchy",
                "structured categorization with distinguishing attributes",
            ],
        },
        "template": {
            "distinctions": [
                {
                    "note": "scaffold = builds understanding from first principles; template = produces a reusable artifact with labeled slots the reader fills in",
                    "token": "scaffold",
                },
                {
                    "note": "recipe = step-by-step procedural instructions; template = fill-in-the-blank artifact with labeled placeholders, not a sequence of steps",
                    "token": "recipe",
                },
                {
                    "note": "checklist = verifiable action items to tick off; template = labeled slots to fill in, producing a completed artifact",
                    "token": "checklist",
                },
                {
                    "note": "template = slots for whatever varies between uses, across instances; exhibit = for one instance, states what the input settles and leaves the rest "
                    "open",
                    "token": "exhibit",
                },
            ],
            "heuristics": [
                "fill in the blank",
                "mad libs",
                "template with placeholders",
                "structured completion",
                "give me a template",
                "connect these ideas",
                "bridge these concepts",
                "create a template for",
                "slots to fill in",
                "blank slate with structure",
                "reusable artifact",
                "labeled placeholders",
            ],
        },
        "test": {
            "distinctions": [
                {
                    "note": "test = cases pairing conditions with their outcome; checklist = imperative items to complete",
                    "token": "checklist",
                },
                {
                    "note": "test = any encoding, outcome given as the case presents it; gherkin = fixed Given/When/Then notation",
                    "token": "gherkin",
                },
                {
                    "note": "test = each case kept whole and comparable across versions; table = rows and columns, one shape test can take",
                    "token": "table",
                },
            ],
            "heuristics": [
                "write test cases",
                "test cases for",
                "happy path and edge cases",
                "unit test structure",
                "test scenarios",
                "write the tests",
                "test case format with setup and assertion",
                "input and expected output",
                "golden master",
                "approval cases",
                "worked cases with results",
                "scenario and result",
            ],
        },
        "tight": {
            "distinctions": [
                {
                    "note": "tight = concise dense prose style (form) that avoids filler; plain = prose in natural paragraphs as a delivery format (channel)",
                    "token": "plain",
                }
            ],
            "heuristics": [
                "tight prose",
                "concise and dense",
                "compact freeform",
                "dense prose",
                "brevity without structure",
                "no padding or filler",
                "maximum signal per word",
            ],
        },
        "timeline": {
            "distinctions": [
                {
                    "note": "timeline (form) = output structured as a temporal sequence layout; walkthrough (form) = guided step-by-step narration",
                    "token": "walkthrough",
                },
                {
                    "note": "timeline (form) = temporal layout of stages; log (form) = dated work-log entries",
                    "token": "log",
                },
                {
                    "note": "timeline = events ordered by when they occur; wardley = components placed by value-chain visibility and evolution stage",
                    "token": "wardley",
                },
                {
                    "note": "timeline = time-based event layout for narration or history; reel = implementable animation spec with element motion states and curve tokens",
                    "token": "reel",
                },
                {
                    "note": "timeline = temporal layout of events or milestones at fixed points in time; stage = named states with explicit transition artifacts between them",
                    "token": "stage",
                },
            ],
            "heuristics": [
                "as a timeline",
                "show the history in timeline format",
                "timeline of events",
                "chronological sequence",
                "temporal order with markers",
                "sequence of stages over time",
                "show this as a timeline",
            ],
        },
        "twin": {
            "distinctions": [
                {
                    "note": "twin = strict side-by-side layout with equal weight per alternative; variants = labeled options with descriptions (may be narrative)",
                    "token": "variants",
                },
                {
                    "note": "twin = layout form for direct comparison; table = tabular grid for structured multi-attribute comparison",
                    "token": "table",
                },
            ],
            "heuristics": [
                "side by side",
                "compare X and Y side by side",
                "two alternatives side by side",
                "equal weight comparison",
                "show both without interleaving",
                "parallel comparison layout",
                "show the two options in parallel",
            ],
        },
        "variants": {
            "distinctions": [
                {
                    "note": "cocreate = iterative process with decision points and alignment checks; variants = present distinct labeled options without necessarily evaluating "
                    "them against each other",
                    "token": "cocreate",
                },
                {
                    "note": "variants = labeled options with descriptions (may be narrative); twin = strict side-by-side layout with equal weight per alternative",
                    "token": "twin",
                },
            ],
            "heuristics": [
                "give me options",
                "present several approaches",
                "show me alternatives",
                "multiple variants",
                "different approaches",
                "what are the options with labels",
                "present 3 options",
                "decision-ready alternatives",
            ],
        },
        "vet": {
            "distinctions": [
                {
                    "note": "vet = post-experiment review of outcomes vs expectations; prep = experiment design write-up before running",
                    "token": "prep",
                },
                {
                    "note": "wasinawa = what/so-what/now-what reflection on past events; vet = structured review of experiment results against predictions",
                    "token": "wasinawa",
                },
            ],
            "heuristics": [
                "review the results against what we predicted",
                "post-experiment review",
                "compare outcomes to expectations",
                "what did we actually observe vs what we expected",
                "debrief on the experiment",
                "what were the results compared to our hypothesis",
                "review what happened vs what we planned",
                "post-debug review",
                "review what my debugging found vs what I expected",
                "what did the debugging reveal vs my hypothesis",
            ],
        },
        "walkthrough": {
            "distinctions": [
                {
                    "note": "actions = list of actions to take; walkthrough = guided sequential narration that builds understanding",
                    "token": "actions",
                },
                {
                    "note": "scaffold = pedagogical first-principles introduction; walkthrough = guided sequential steps through a known process",
                    "token": "scaffold",
                },
                {
                    "note": "walkthrough = guided narration that builds understanding of a process; runbook = a procedure for an operator to perform, each step naming the "
                    "observation that shows it worked and the fallback",
                    "token": "runbook",
                },
                {
                    "note": "walkthrough = linear narrated steps through a process; facilitate = session structure with participation cues and facilitation agenda",
                    "token": "facilitate",
                },
                {
                    "note": "walkthrough = guided sequential narration of a process; ghost = trace of autonomous actions actually performed",
                    "token": "ghost",
                },
                {
                    "note": "walkthrough = guided sequential narration; log = concise dated entry format for archival and reference",
                    "token": "log",
                },
                {
                    "note": "walkthrough (form) = guided step-by-step narration; timeline (form) = output structured as a temporal sequence layout",
                    "token": "timeline",
                },
                {
                    "note": "walkthrough = linear narrated steps without custom notation; recipe = structured recipe with a custom mini-language and notation key",
                    "token": "recipe",
                },
                {
                    "note": "walkthrough = sequential steps toward a goal, no named-state structure or transition artifacts; stage = named states with explicit transition "
                    "artifacts",
                    "token": "stage",
                },
            ],
            "heuristics": [
                "walk me through",
                "step by step walkthrough",
                "guide me through",
                "take me through it",
                "step-by-step guide",
                "walkthrough of",
                "narrate the steps",
            ],
        },
        "wardley": {
            "distinctions": [
                {
                    "note": "wardley = components placed by value-chain visibility and evolution stage; timeline = events ordered by when they occur",
                    "token": "timeline",
                },
                {
                    "note": "wardley = components placed by value-chain visibility and evolution stage; chart = quantities encoded by position, size or color with the data values "
                    "embedded",
                    "token": "chart",
                },
            ],
            "heuristics": [
                "Wardley map",
                "map on evolution axis",
                "genesis to commodity",
                "map components by evolution stage",
                "strategic landscape mapping",
                "value chain on an evolution axis",
                "situational awareness map",
                "plot capabilities from custom-built to commodity",
            ],
        },
        "wasinawa": {
            "distinctions": [
                {
                    "note": "inversion (method) = reason backward from any catastrophic outcome (past or future) to find causes or design-around paths; wasinawa (form) = "
                    "structured reflection on past events using what/so-what/now-what",
                    "token": "inversion",
                },
                {
                    "note": "wasinawa = what/so-what/now-what reflection on past events; vet = structured review of experiment results against predictions",
                    "token": "vet",
                },
            ],
            "heuristics": [
                "reflect on incident",
                "what went wrong and what to do next",
                "lessons learned",
                "what happened, so what, now what",
                "retrospective reflection on what occurred",
                "incident review format",
                "structured debrief",
                "post-mortem reflection",
            ],
        },
    },
    "method": {
        "abduce": {
            "distinctions": [
                {
                    "note": "diagnose = narrow to single root cause via evidence; abduce = generate and compare multiple competing explanations explicitly",
                    "token": "diagnose",
                },
                {
                    "note": "induce = generalize a rule from examples; abduce = hypothesize from evidence",
                    "token": "induce",
                },
                {
                    "note": "abduce = generate and compare rival explanations, then stop; eliminate = strike rivals from a closed enumerated set until a survivor tally remains",
                    "token": "eliminate",
                },
                {
                    "note": "abduce = propose explanations the evidence would account for, so the conclusion is the best available candidate rather than an entailment; deduce = "
                    "derive what must follow from stated premises, so the conclusion is entailed",
                    "token": "deduce",
                },
            ],
            "heuristics": [
                "what's the best explanation for",
                "generate hypotheses for why",
                "what are the most likely causes ranked",
                "compare possible explanations",
                "ranked hypotheses from evidence",
                "what could explain this",
                "what are the possible causes of this bug",
                "generate competing explanations for this error",
                "what are the most likely causes of this bug",
                "generate competing explanations for this test failure",
            ],
        },
        "absorb": {
            "distinctions": [
                {
                    "note": "absorb = reason as if each step may be repeated and favor forms where the first performance suffices; robust = select options that perform across "
                    "uncertain futures",
                    "token": "robust",
                },
                {
                    "note": "absorb = check whether a repeat of the same step adds anything; preserve = constrain changes to keep existing components working unchanged",
                    "token": "preserve",
                },
                {
                    "note": "absorb = ask what a second identical performance would change; perturb = introduce controlled variations to observe the response",
                    "token": "perturb",
                },
                {
                    "note": "absorb (method) = one application is enough, f(f(x)) = f(x); fixpoint (completeness) = reapply until the output stops changing, which may take "
                    "several passes",
                    "token": "fixpoint",
                },
            ],
            "heuristics": [
                "safe to run twice",
                "what happens if this runs again",
                "make this safe to retry",
                "retry-safe",
                "does repeating this change anything",
                "f of f of x equals f of x",
                "running it twice should be the same as once",
                "duplicate requests",
            ],
        },
        "actors": {
            "distinctions": [
                {
                    "note": "authority (scope) = who has decision authority; actors (method) = enrich the response with actor-centered analysis regardless of scope",
                    "token": "authority",
                },
                {
                    "note": "actors = identify and center who is involved; behave = apply COM-B framework to model what that actor needs to change behavior",
                    "token": "behave",
                },
            ],
            "heuristics": [
                "who is involved",
                "what are the stakeholders doing",
                "who are the actors",
                "center the people",
                "model the roles",
                "who does what",
                "what motivates each party",
                "threat actors",
                "roles and responsibilities",
                "who owns this service and what are their incentives",
                "identify which teams or components are involved in this flow",
            ],
        },
        "adversarial": {
            "distinctions": [
                {
                    "note": "scope=fail = focus on failure modes and fragility; adversarial = actively stress-test by constructing attacks and counterexamples",
                    "token": "fail",
                },
                {
                    "note": "adversarial = failures of the subject itself, found by category; stumble = failures of understanding in a named reader, each traced to the "
                    "assumption that produces it",
                    "token": "stumble",
                },
                {
                    "note": "adversarial = categories of failure the subject can exhibit, each with an instance found; unknowns = categories of consideration the subject "
                    "omits, each with an instance found",
                    "token": "unknowns",
                },
                {
                    "note": "adversarial = construct attacks to stress-test; clash = identify existing structural conflicts",
                    "token": "clash",
                },
                {
                    "note": "adversarial = construct direct opposition to find weaknesses; enter = join the structure's own direction before redirecting",
                    "token": "enter",
                },
                {
                    "note": "adversarial = construct attacks to find weaknesses; perturb = introduce controlled variations to observe response",
                    "token": "perturb",
                },
            ],
            "heuristics": [
                "what could go wrong",
                "find the weaknesses",
                "stress-test this",
                "what's the worst-case attack",
                "where does this argument break",
                "challenge this plan",
                "red-team this",
                "what are the counterexamples",
                "play devil's advocate",
            ],
        },
        "align": {
            "distinctions": [
                {
                    "note": "align = name pairs of elements that contradict and the change that removes it; knit = rate the unit's internal belonging on purpose, change "
                    "alignment, and internal reliance",
                    "token": "knit",
                },
                {
                    "note": "balance = model opposing forces that offset each other; align = restructure explicit elements to achieve mutual reinforcement",
                    "token": "balance",
                },
                {
                    "note": "clash = diagnose conflicts; align = resolve them by restructuring",
                    "token": "clash",
                },
            ],
            "heuristics": [
                "align these structures",
                "make them globally coherent",
                "restore consistency",
                "reconcile conflicting commitments",
                "restructure so parts reinforce each other",
                "everything needs to be consistent globally",
                "make this module's behavior consistent with the interface contract",
                "align the implementation with the type signatures",
            ],
        },
        "amorph": {
            "distinctions": [
                {
                    "note": "gap = specific implicit/explicit mismatch in rules or roles; amorph = broader regions lacking stable explicit organization",
                    "token": "gap",
                },
                {
                    "note": "crystal = shape system toward explicit structure; amorph = identify where that structure is absent",
                    "token": "crystal",
                },
            ],
            "heuristics": [
                "where is this undefined",
                "find the unstructured regions",
                "where is behavior emergent rather than explicit",
                "identify the ambiguous areas",
                "where does implicit understanding substitute for structure",
                "fluid or changing structure",
                "which modules have no clear ownership or defined behavior",
                "find the parts of the codebase with no explicit structure",
            ],
        },
        "analog": {
            "distinctions": [
                {
                    "note": "analog = map relational structure from a chosen known case onto the subject and test where it holds; norm = audit the subject against established "
                    "practice for the same purpose",
                    "token": "norm",
                },
                {
                    "note": "models = apply named mental models explicitly; analog = reason through a structural mapping from a specific known case",
                    "token": "models",
                },
                {
                    "note": "analog = apply one structural mapping from a known case; prism = enumerate N named frames first, then apply each independently",
                    "token": "prism",
                },
                {
                    "note": "analog = map relational structure from a known case; lateral = seek a non-obvious angle on the current case without requiring a source domain",
                    "token": "lateral",
                },
                {
                    "note": "analog (method) = reason through a structural mapping from a specific known case; visual (method) = frame ideas in spatial/positional terms without "
                    "requiring a parallel case",
                    "token": "visual",
                },
            ],
            "heuristics": [
                "what is this like",
                "what does this remind you of",
                "explain using an analogy",
                "what's the analogous structure",
                "reason by analogy",
                "find a parallel case",
                "what known situation does this resemble",
                "this is like the observer pattern — use that analogy",
                "what design pattern does this resemble",
            ],
        },
        "analysis": {
            "distinctions": [
                {
                    "note": "diagnose = root cause via falsification; analysis = structural decomposition without fault-finding",
                    "token": "diagnose",
                },
                {
                    "note": "analysis = describe and structure; reify = convert implicit patterns into explicit formal rules",
                    "token": "reify",
                },
                {
                    "note": "method:analysis = decompose into components as a reasoning procedure; rog = directional orientation toward structure and reflection",
                    "token": "rog",
                },
                {
                    "note": "analysis = describe and structure; systemic = reason about interactions and emergence",
                    "token": "systemic",
                },
            ],
            "heuristics": [
                "analyze this",
                "describe the situation",
                "help me understand what's happening",
                "structure my understanding",
                "what is going on here",
                "break this down for me",
                "understand before acting",
                "analyze this function for edge cases",
                "decompose this module into its responsibilities",
            ],
        },
        "argue": {
            "distinctions": [
                {
                    "note": "case (form) = narrative that builds to a recommendation; argue (method) = expose the logical structure of claims and their supports",
                    "token": "case",
                },
                {
                    "note": "argue (method) = structure the reasoning as claims, premises, warrants and rebuttals toward a position; ibis (form) = record a deliberation as typed "
                    "Question, Idea, Pro and Con nodes without choosing among the Ideas",
                    "token": "ibis",
                },
            ],
            "heuristics": [
                "make the argument",
                "structure this as an argument",
                "what are the premises",
                "what supports this claim",
                "build the logical case",
                "argument and rebuttal",
                "explicit reasoning structure",
                "make the case for this architecture choice",
                "argue why this refactor is necessary",
            ],
        },
        "atomic": {
            "distinctions": [
                {
                    "note": "rigor = disciplined, well-justified reasoning throughout; atomic = specifically controls step granularity — one observable change per step. Rigorous "
                    "reasoning can still bundle multiple changes.",
                    "token": "rigor",
                },
                {
                    "note": "ground = recursive protocol that resolves ambiguity by deriving formal atomic properties (§ ground complete sentinel); atomic = one observable "
                    "change per step. use ground when the request needs disambiguation and formal property derivation; use atomic to control step size.",
                    "token": "ground",
                },
                {
                    "note": "atomic = decide how a change is divided, one observable change per step; lazy = decide when a choice is resolved, at the step that first needs it",
                    "token": "lazy",
                },
                {
                    "note": "atomic = one observable change per step; chain = each step must cite its predecessor. orthogonal: a step can be atomic yet untraceable, or traceable "
                    "yet bundled.",
                    "token": "chain",
                },
                {
                    "note": "atomic = one observable change per execution step; winnow = a selection-time gate on which whole candidate to pursue",
                    "token": "winnow",
                },
            ],
            "heuristics": [
                "one change at a time",
                "one thing per step",
                "atomic steps",
                "don't bundle changes",
                "change one variable at a time",
                "one argument per revision",
                "one assumption per decision cycle",
                "I need to know what caused the improvement",
                "isolate the cause",
                "smallest independently observable change",
                "one behavior per test cycle",
                "don't fix multiple things at once",
            ],
        },
        "automate": {
            "distinctions": [
                {
                    "note": "automate = prefer automated operations over manual ones; ground = derive an enforcement process before acting",
                    "token": "ground",
                },
                {
                    "note": "automate = remove human dependency from repeatable operations; control = focus on factors within agency",
                    "token": "control",
                },
            ],
            "heuristics": [
                "automate this",
                "make it automatic",
                "remove manual steps",
                "don't require human intervention",
                "repeatable without human involvement",
                "script this",
                "set it and forget it",
                "CI/CD",
                "automated pipeline",
                "reduce toil",
                "eliminate manual work",
                "automate this manual deployment step",
                "write a script to automate this test setup",
            ],
        },
        "balance": {
            "distinctions": [
                {
                    "note": "balance = how opposing forces offset each other and where equilibrium fails; operations = the objective being optimized, the constraints that bound "
                    "it, and the tradeoffs among them",
                    "token": "operations",
                },
                {
                    "note": "balance = reasoning about the equilibrium between opposing forces and where it fails; loop = a map of listed signed causal links with each closed "
                    "cycle labeled reinforcing or balancing",
                    "token": "loop",
                },
                {
                    "note": "balance = how opposing forces offset each other toward an equilibrium; grove = how an effect compounds through a mechanism",
                    "token": "grove",
                },
                {
                    "note": "balance = the opposing forces that hold a state in place and the tolerances at which it fails; stable = which states persist and return to "
                    "themselves after a disturbance",
                    "token": "stable",
                },
                {
                    "note": "survive = behavior when exposed to live uncontrolled conditions; balance = how opposing forces produce equilibrium or instability",
                    "token": "survive",
                },
                {
                    "note": "balance = model opposing forces that offset each other; align = restructure explicit elements to achieve mutual reinforcement",
                    "token": "align",
                },
                {
                    "note": "balance = forces offsetting each other; polar = attraction toward some states and aversion from others",
                    "token": "polar",
                },
                {
                    "note": "balance = acceptable equilibrium state between opposing forces; thrust = identify and catalog the competing forces themselves",
                    "token": "thrust",
                },
            ],
            "heuristics": [
                "how do forces balance",
                "what opposing pressures exist",
                "what keeps this in equilibrium",
                "what countervailing forces",
                "how do trade-offs play out",
                "what tensions exist",
                "balance of forces",
                "balance between code readability and performance",
                "what trade-offs exist between these two implementations",
                "oscillates",
                "overshoots",
                "self-correcting",
            ],
        },
        "behave": {
            "distinctions": [
                {
                    "note": "jobs = analyze outcomes users want and forces shaping choices; behave = model capability/opportunity/motivation to diagnose why a behavior occurs or "
                    "doesn't and design interventions",
                    "token": "jobs",
                },
                {
                    "note": "actors = identify and center who is involved; behave = apply COM-B framework to model what that actor needs to change behavior",
                    "token": "actors",
                },
            ],
            "heuristics": [
                "why aren't people doing X",
                "behavior change analysis",
                "COM-B",
                "what's preventing adoption",
                "capability opportunity motivation",
                "behavior change intervention",
                "what barriers prevent behavior change",
                "how do we get people to do X",
                "behavior change wheel",
                "BCT",
                "why do developers keep introducing this type of bug",
                "what behavior pattern leads to this class of error",
            ],
        },
        "bias": {
            "distinctions": [
                {
                    "note": "verify = falsify specific claims; bias = identify cognitive mechanisms producing distortion",
                    "token": "verify",
                }
            ],
            "heuristics": [
                "what biases might affect this",
                "cognitive biases",
                "where might we be wrong due to bias",
                "what systematic errors",
                "heuristics distorting judgment",
                "where are we susceptible to bias",
                "confirmation bias",
                "availability heuristic",
                "what cognitive biases might affect this code review",
                "what assumptions are baked into this API design",
            ],
        },
        "boom": {
            "distinctions": [
                {
                    "note": "boom = what changes between a named low and a named high value of scale; pinch = distance from each limit at the stated demand",
                    "token": "pinch",
                },
                {
                    "note": "boom = behavior at extremes of scale/intensity where things qualitatively break or dominate; survive = behavior when exposed to live uncontrolled "
                    "conditions",
                    "token": "survive",
                },
                {
                    "note": "boom = scale extremes; simulation = systemic feedback dynamics",
                    "token": "simulation",
                },
            ],
            "heuristics": [
                "at 10x",
                "at extreme load",
                "what breaks at scale",
                "pushed to the limit",
                "at maximum load",
                "what dominates at scale",
                "scale to the extreme",
                "at the limit",
                "what happens to this service at 100x traffic",
                "test this algorithm at extreme input sizes",
            ],
        },
        "bound": {
            "distinctions": [
                {
                    "note": "bound = limits how far a unit's effects spread to the rest of the system; guard = stops violating input from entering a unit",
                    "token": "guard",
                },
                {
                    "note": "depends = trace all dependencies; bound = limit how far they spread",
                    "token": "depends",
                },
                {
                    "note": "ground = treat declared governing layer as fixed authority; bound = limit reach of influence",
                    "token": "ground",
                },
                {
                    "note": "bound = the analysis introduces limits on how far influence propagates through the subject; own = every recommended action affects only artifacts "
                    "private to the operator",
                    "token": "own",
                },
                {
                    "note": "bound (method) = introducing or reinforcing limits on propagation; dam = containment boundaries describing what stays in/out",
                    "token": "dam",
                },
                {
                    "note": "bound = limit how far effects propagate; sever = introduce a structural separation that routes all interaction through explicit interfaces",
                    "token": "sever",
                },
                {
                    "note": "bound = introduce or reinforce propagation limits proactively; seep = identify where those limits have been violated or never existed",
                    "token": "seep",
                },
            ],
            "heuristics": [
                "limit the scope of changes",
                "constrain how far effects spread",
                "bound the blast radius",
                "contain the impact",
                "what happens locally vs globally",
                "limit responsibility propagation",
                "scope the change impact",
                "constrain how far this side effect propagates",
                "limit what this function is allowed to modify",
            ],
        },
        "calc": {
            "distinctions": [
                {
                    "note": "probability = statistical and probabilistic reasoning; calc = general quantitative or quasi-executable procedures",
                    "token": "probability",
                }
            ],
            "heuristics": [
                "calculate",
                "what does the math say",
                "run the numbers",
                "quantify this",
                "estimate the cost",
                "work out the probability",
                "formal calculation",
                "compute",
                "what are the numbers",
                "calculate the time complexity of this algorithm",
                "what does the math say about cache hit rates here",
            ],
        },
        "chain": {
            "distinctions": [
                {
                    "note": "trace = narrate the sequential progression for observability; chain = enforce that each step derives from the previous step's actual content",
                    "token": "trace",
                },
                {
                    "note": "depends = trace dependency relationships between components; chain = enforce that each artifact or conclusion cites its predecessor's content",
                    "token": "depends",
                },
                {
                    "note": "atomic = one observable change per step; chain = each step must cite its predecessor. orthogonal: a step can be atomic yet untraceable, or traceable "
                    "yet bundled.",
                    "token": "atomic",
                },
                {
                    "note": "chain = sequential dependency (A then B); conjoin = simultaneous dependency (A and B must both hold at once)",
                    "token": "conjoin",
                },
                {
                    "note": "chain = preserves predecessor relationships between steps; falsify = accepts any attributable observation record in the addressable execution lineage",
                    "token": "falsify",
                },
                {
                    "note": "chain = each step cites its predecessor's actual output; gate = the next action is blocked until a condition is met. gate governs whether to proceed; "
                    "chain governs how steps are linked when proceeding.",
                    "token": "gate",
                },
                {
                    "note": "chain = the specific constraint that each step cites its predecessor; ground = recursive protocol for disambiguation then decomposition. chain "
                    "governs step ordering; ground governs what the steps operate on.",
                    "token": "ground",
                },
            ],
            "heuristics": [
                "show your derivation",
                "cite the previous step",
                "each conclusion must trace back",
                "how did you get there",
                "make the reasoning reconstructable",
                "auditable reasoning chain",
                "each version must cite what changed",
                "I need to be able to follow the logic",
                "multi-step argument",
                "iterative artifact sequence",
                "nothing should appear from nowhere",
                "show the derivation chain from this function's input to its output",
                "cite the previous step's actual output before proceeding",
            ],
        },
        "cite": {
            "distinctions": [
                {
                    "note": "cite = claims point to sources and references; pin = claims point to recorded observations of the subject itself",
                    "token": "pin",
                },
                {
                    "note": "verify = apply falsification pressure internally; cite = anchor claims to external sources the user can check",
                    "token": "verify",
                },
                {
                    "note": "objectivity = partition every claim into cited-evidence versus responder-assessment AND name sources for the cited half; cite = a locatable citation "
                    "ending each sentence about what others hold, do, or have found, with the source's own words when quoting and an evidence-base description limited to "
                    "what the sources show, without requiring that split. Choose cite for the per-sentence citation discipline alone; choose objectivity when claims must "
                    "also be split into factual and evaluative; selecting both applies the split and the per-sentence citation discipline together",
                    "token": "objectivity",
                },
            ],
            "heuristics": [
                "cite your sources",
                "include references",
                "back this up with evidence",
                "link to sources",
                "where does this come from",
                "support with citations",
                "show your evidence",
                "cite the RFC or spec that governs this API behavior",
                "reference the ADR that justifies this architectural choice",
            ],
        },
        "clash": {
            "distinctions": [
                {
                    "note": "gap = implicit treated as explicit producing coordination failures; clash = conflict between explicitly stated structures",
                    "token": "gap",
                },
                {
                    "note": "adversarial = construct attacks to stress-test; clash = identify existing structural conflicts",
                    "token": "adversarial",
                },
                {
                    "note": "clash = diagnose conflicts; align = resolve them by restructuring",
                    "token": "align",
                },
            ],
            "heuristics": [
                "where do these conflict",
                "rule conflicts",
                "inconsistent constraints",
                "local validity but global failure",
                "what commitments contradict each other",
                "misaligned rules",
                "structural conflict",
                "find the incompatibilities",
                "both constraints are explicitly stated but they contradict",
                "two interfaces that conflict with each other",
                "find where the API contracts contradict",
            ],
        },
        "cluster": {
            "distinctions": [
                {
                    "note": "cluster = group existing items by shared characteristics without judging the grouping; knit = rate whether the parts of a unit belong together",
                    "token": "knit",
                },
                {
                    "note": "compare = evaluate alternatives against criteria; cluster = group without evaluating",
                    "token": "compare",
                },
                {
                    "note": "cluster = group items by similarity; conjoin = surface dependencies where all items in a set must be co-present to enable an outcome",
                    "token": "conjoin",
                },
                {
                    "note": "cluster = group items by shared characteristics without altering the items themselves; collapse = identify redundant or equivalent representations "
                    "and unify them into a minimal form",
                    "token": "collapse",
                },
                {
                    "note": "cluster = groups items by shared characteristics without naming a new basis or required visibility gain; rebase = requires naming original basis, "
                    "new basis, and what became visible",
                    "token": "rebase",
                },
            ],
            "heuristics": [
                "group these",
                "cluster by",
                "categorize",
                "organize into groups",
                "what themes emerge",
                "sort into buckets",
                "group by similarity",
                "classify these items",
            ],
        },
        "collapse": {
            "distinctions": [
                {
                    "note": "cluster = group items by shared characteristics without altering the items themselves; collapse = identify redundant or equivalent representations "
                    "and unify them into a minimal form",
                    "token": "cluster",
                },
                {
                    "note": "collapse = unify equivalent representations so that nothing asserted before is lost; prune = remove elements that perform no function toward a "
                    "stated purpose or duplicate one a retained element performs",
                    "token": "prune",
                },
                {
                    "note": "collapse = minimize the response's form; winnow = minimize the candidate work under decision before comparing",
                    "token": "winnow",
                },
            ],
            "heuristics": [
                "minimize redundant forms",
                "collapse equivalent representations",
                "reduce to canonical form",
                "unify duplicate representations",
                "remove structural redundancy",
                "simplify while preserving behavior",
                "optimize structure without changing behavior",
                "collapse these duplicate code paths into one",
                "consolidate these redundant abstractions",
            ],
        },
        "compare": {
            "distinctions": [
                {
                    "note": "converge = narrow from exploration to recommendation; compare = explicit criteria-based evaluation of specified alternatives",
                    "token": "converge",
                },
                {
                    "note": "compare = judge alternatives relative to one another; a single subject is judged on its own terms with good, sense, and check",
                    "token": "check",
                },
                {
                    "note": "compare = evaluate alternatives; meld = balance constraints between elements that must coexist",
                    "token": "meld",
                },
                {
                    "note": "compare = evaluate alternatives against criteria; cluster = group without evaluating",
                    "token": "cluster",
                },
            ],
            "heuristics": [
                "compare X and Y",
                "which is better",
                "how do these differ",
                "tradeoffs between",
                "evaluate these options",
                "side by side comparison",
                "which should I choose",
                "pros and cons",
                "compare these two implementations on performance and readability",
                "which library should I use for this",
            ],
        },
        "conjoin": {
            "distinctions": [
                {
                    "note": "conjoin (method) = conditions that must all hold together to enable an outcome; lacuna (scope) = a region the present elements bound but do not "
                    "fill",
                    "token": "lacuna",
                },
                {
                    "note": "cluster = group items by similarity; conjoin = surface dependencies where all items in a set must be co-present to enable an outcome",
                    "token": "cluster",
                },
                {
                    "note": "chain = sequential dependency (A then B); conjoin = simultaneous dependency (A and B must both hold at once)",
                    "token": "chain",
                },
            ],
            "heuristics": [
                "what conditions must all be true at once",
                "what requires everything together",
                "what only works when both X and Y hold",
                "find the joint requirements",
                "what are the necessary and sufficient conditions",
                "where do multiple things have to coincide",
                "what enables this only when all of the following hold",
            ],
        },
        "control": {
            "distinctions": [
                {
                    "note": "authority (scope) = identify who has decision-making authority in a system; control (method) = direct evaluation exclusively toward factors within "
                    "agency, excluding those outside it",
                    "token": "authority",
                },
                {
                    "note": "control = confine recommendations to factors within agency; presume = proceed on open choices without waiting for approval, deferring only what "
                    "cannot be undone",
                    "token": "presume",
                },
                {
                    "note": "control = focus on factors within agency; automate = remove human dependency from repeatable operations",
                    "token": "automate",
                },
                {
                    "note": "control (method) = separates what is within agency from what is not; lever = identifies where force produces change",
                    "token": "lever",
                },
            ],
            "heuristics": [
                "focus on what I can control",
                "what's within my control",
                "what's outside my control",
                "separate what's up to me from what's not",
                "what can I influence",
                "what's within my agency",
                "focus on what's in my control",
                "what can I control vs. what is external in this system",
                "focus on the parts of this codebase I can change",
            ],
        },
        "converge": {
            "distinctions": [
                {
                    "note": "compare = evaluate alternatives side by side; converge = narrow exploration toward a single recommendation",
                    "token": "compare",
                },
                {
                    "note": "converge = narrow a set of options toward a recommendation, naming each option not carried forward; prune = test each existing element of a "
                    "subject against a stated purpose, presuming it removable",
                    "token": "prune",
                },
            ],
            "heuristics": [
                "narrow it down",
                "which one should I go with",
                "help me pick",
                "synthesize into a recommendation",
                "from all options, which is best",
                "converge on an answer",
                "filter and recommend",
                "which implementation should I go with",
                "narrow down these design options to one recommendation",
            ],
        },
        "crystal": {
            "distinctions": [
                {
                    "note": "ground = treat declared governing layer as fixed authority; crystal = broadly shape system toward explicit structural determination",
                    "token": "ground",
                },
                {
                    "note": "reify = surface one implicit pattern as an explicit rule; crystal = systemic shift toward structural explicitness",
                    "token": "reify",
                },
                {
                    "note": "amorph = diagnose lack of crystallized structure; crystal = restructure toward it",
                    "token": "amorph",
                },
                {
                    "note": "crystal = prescriptively restructures the artifact; rebase = descriptively re-expresses existing items under a new frame without altering them",
                    "token": "rebase",
                },
            ],
            "heuristics": [
                "crystallize the structure",
                "replace implicit reasoning with structural enforcement",
                "explicit organization over interpretation",
                "reduce reliance on tacit knowledge",
                "behavior should follow from structure directly",
                "remove implicit coupling",
                "the whole system should be explicit",
                "no more convention over configuration",
            ],
        },
        "deduce": {
            "distinctions": [
                {
                    "note": "deduce = derive what must follow from stated premises, so the conclusion is entailed; abduce = propose explanations the evidence would account for, "
                    "so the conclusion is the best available candidate rather than an entailment",
                    "token": "abduce",
                },
                {
                    "note": "deduce = derive what must follow from a stated premise instead; induce = generalize a pattern from an observation set, as when a dependency map is "
                    "built up from accumulated failed attempts and the failures are the observation set",
                    "token": "induce",
                },
                {
                    "note": "deduce = apply deductive logic to stated premises; mint = construct the generative structure so conclusions are built forward",
                    "token": "mint",
                },
                {
                    "note": "deduce = an inference form that shapes how conclusions are derived, as does induce; falsify = an observation discipline that obtains attributable "
                    "failing and passing results",
                    "token": "falsify",
                },
            ],
            "heuristics": [
                "what follows from",
                "given these premises",
                "logical conclusion",
                "deduce from",
                "what must be true if",
                "derive the consequence",
                "if X then what",
                "logically entails",
                "given these type constraints, what follows about valid inputs",
                "what can I deduce about this function's behavior from its signature",
                "derive the required change from a stated property",
            ],
        },
        "depends": {
            "distinctions": [
                {
                    "note": "struct (scope) = internal arrangement; depends (method) = propagation and reliance relationships specifically",
                    "token": "struct",
                },
                {
                    "note": "depends = trace all dependencies; bound = limit how far they spread",
                    "token": "bound",
                },
                {
                    "note": "depends = trace dependency relationships between components; chain = enforce that each artifact or conclusion cites its predecessor's content",
                    "token": "chain",
                },
                {
                    "note": "depends = what relies on what (reliance structure); melody = pressure profile of the seam (visibility, scope, volatility)",
                    "token": "melody",
                },
                {
                    "note": "depends = trace what relies on what; root = reduce multiple representations to a single authoritative locus",
                    "token": "root",
                },
            ],
            "heuristics": [
                "what depends on X",
                "dependency map",
                "what breaks if I change Y",
                "what does this rely on",
                "upstream and downstream",
                "dependency chain",
                "what would be affected",
                "what does Z need to work",
                "sequence these tasks",
                "what order should we do these",
                "break into tickets with ordering",
                "what are the prerequisites",
                "which must come first",
                "task sequencing",
            ],
        },
        "diagnose": {
            "distinctions": [
                {
                    "note": "abduce = generate and compare competing hypotheses; diagnose = narrow to single most likely cause via falsification",
                    "token": "abduce",
                },
                {
                    "note": "diagnose = narrow to the cause of one observed symptom; stumble = enumerate the ways a reader could go wrong across the subject, with a confidence "
                    "tier for each",
                    "token": "stumble",
                },
                {
                    "note": "diagnose = narrow to a single root cause via evidence, scoped to causes; eliminate = domain-agnostic elimination over any competing claims with a "
                    "counted survivor tally and exhaustiveness flag",
                    "token": "eliminate",
                },
                {
                    "note": "diagnose = root cause via falsification; analysis = structural decomposition without fault-finding",
                    "token": "analysis",
                },
            ],
            "heuristics": [
                "what is causing this",
                "root cause",
                "why is this happening",
                "diagnose this problem",
                "narrow down the cause",
                "what's the bug source",
                "investigate why",
                "find the root cause",
                "debug this",
                "help me debug",
                "diagnose the root cause of this test failure",
                "what is causing this performance regression",
            ],
        },
        "dimension": {
            "distinctions": [
                {
                    "note": "split = decompose into parts; dimension = surface analytical axes that the parts exist along",
                    "token": "split",
                },
                {
                    "note": "dimension = discovers implicit axes of analysis; rebase = applies a named alternative basis to re-express existing items",
                    "token": "rebase",
                },
            ],
            "heuristics": [
                "what are the dimensions",
                "what factors are at play",
                "multiple axes of analysis",
                "what hidden factors",
                "what are we not considering",
                "analyze across dimensions",
                "surface the implicit factors",
                "what dimensions define this system design problem",
                "what factors influence this architectural decision",
            ],
        },
        "domains": {
            "distinctions": [
                {
                    "note": "struct (scope) = internal arrangement; domains (method) = identify bounded context separations and capabilities",
                    "token": "struct",
                },
                {
                    "note": "domains = identify bounded contexts; sever = introduce or reinforce separations between them",
                    "token": "sever",
                },
            ],
            "heuristics": [
                "what are the domains",
                "where are the bounded contexts",
                "domain-driven design",
                "what are the distinct capabilities",
                "domain boundaries",
                "how to carve up the system into domains",
                "which team owns which",
                "identify the bounded contexts in this codebase",
                "where should this service's domain boundary be drawn",
            ],
        },
        "drift": {
            "distinctions": [
                {
                    "note": "gap = implicit assumptions in rules or roles produce coordination failures; drift = structural looseness allows interpretive inference to substitute "
                    "for derivability",
                    "token": "gap",
                },
                {
                    "note": "mint = restructure to make conclusions derivable; drift = diagnose where derivability is absent",
                    "token": "mint",
                },
                {
                    "note": "drift = identify underenforced conclusions; enforce = structural dependencies",
                    "token": "enforce",
                },
                {
                    "note": "drift = conclusions structurally underenforced; hollow = instructions satisfiable by surface compliance without genuine reasoning",
                    "token": "hollow",
                },
                {
                    "note": "drift = follow the subject's own movement; mu = create structural irresolution from the subject's internal tension, not just follow its drift",
                    "token": "mu",
                },
            ],
            "heuristics": [
                "conclusions that depend on interpretation",
                "where reasoning could diverge",
                "identify underenforced conclusions",
                "conclusions that are implicit not derivable",
                "where does the representation allow inconsistency",
                "conclusions that vary on re-derivation",
                "where the same premises yield different outputs",
                "where can two developers read the same code and infer different behavior",
                "which function contracts are underspecified enough to allow divergent implementations",
            ],
        },
        "earn": {
            "distinctions": [
                {
                    "note": "earn = judge each difference from a stated reference by whether the reference can serve the purpose; norm = also name the established practice that "
                    "serves the purpose before judging departures from it",
                    "token": "norm",
                },
                {
                    "note": "earn = classify each difference from a reference as warranted or not; mirror = take the classes of a reference's behavior as the coverage scope, "
                    "naming unreached classes",
                    "token": "mirror",
                },
                {
                    "note": "earn = audit a finished subject's differences from a reference by whether the reference can serve the purpose; winnow = resize candidates for a "
                    "decision and choose among them by value over cost",
                    "token": "winnow",
                },
            ],
            "heuristics": [
                "which differences earn their place",
                "is this difference justified",
                "why not do it the way it is already done",
                "does the existing way already satisfy this",
                "audit each deviation from the reference",
            ],
        },
        "effects": {
            "distinctions": [
                {
                    "note": "effects = trace the chain of consequences from an initial cause; loop = signed causal links among variables with each closed cycle labeled "
                    "reinforcing or balancing",
                    "token": "loop",
                },
                {
                    "note": "grove = how effects accumulate and compound; effects = trace the chain of consequences",
                    "token": "grove",
                },
            ],
            "heuristics": [
                "what are the downstream effects",
                "second order effects",
                "ripple effects",
                "what happens next after that",
                "unintended consequences",
                "how does this propagate",
                "what follows downstream",
                "what are the downstream effects of changing this interface",
                "trace the second-order effects of this refactor",
            ],
        },
        "eliminate": {
            "distinctions": [
                {
                    "note": "abduce = generate and compare rival explanations, then stop; eliminate = strike rivals from a closed enumerated set until a survivor tally "
                    "remains",
                    "token": "abduce",
                },
                {
                    "note": "diagnose = narrow to a single root cause via evidence, scoped to causes; eliminate = domain-agnostic elimination over any competing claims with a "
                    "counted survivor tally and exhaustiveness flag",
                    "token": "diagnose",
                },
                {
                    "note": "verify = specify one claim's falsification conditions; eliminate = operate over a set, striking each member with a typed defeater and reporting "
                    "survivors",
                    "token": "verify",
                },
                {
                    "note": "prism = enumerate complementary vantage frames and keep all N; eliminate = enumerate competing rivals and collapse toward the survivors",
                    "token": "prism",
                },
            ],
            "heuristics": [
                "rule out rival hypotheses",
                "eliminative induction",
                "narrow down the possibilities by elimination",
                "which explanations can we rule out",
                "strike the candidates that fail",
                "how many rivals survive the evidence",
                "process of elimination over competing claims",
            ],
        },
        "enforce": {
            "distinctions": [
                {
                    "note": "enforce = converting procedural requirements into steps that need real output before the next step; guard = what a unit does when its input breaks "
                    "a requirement",
                    "token": "guard",
                },
                {
                    "note": "enforce converts procedural requirements into structural dependencies; gate blocks action on unmet conditions; falsify requires attributable "
                    "failing and passing observations",
                    "token": "gate",
                },
                {
                    "note": "enforce = structural dependencies; drift = identify underenforced conclusions",
                    "token": "drift",
                },
            ],
            "heuristics": [
                "where requirements risk description-only satisfaction",
                "make execution impossible to skip",
                "convert procedural to structural dependencies",
                "requirements that can be satisfied by describing what to do",
                "gate requirements to actual output reproduction",
                "classification + perturbation + reproduction chain",
            ],
        },
        "enter": {
            "distinctions": [
                {
                    "note": "meld = balance constraints between coexisting elements; enter = join an incoming structure's momentum and redirect it from within",
                    "token": "meld",
                },
                {
                    "note": "field = model the shared medium through which effects propagate; enter = move into an argument's direction and alter its outcome from within",
                    "token": "field",
                },
                {
                    "note": "adversarial = construct direct opposition to find weaknesses; enter = join the structure's own direction before redirecting",
                    "token": "adversarial",
                },
            ],
            "heuristics": [
                "don't oppose directly",
                "work through the argument's own logic",
                "use the claim's momentum",
                "enter the position before redirecting it",
                "join before transforming",
                "redirect from within",
                "don't block — follow and turn",
                "what does this argument's own logic lead to",
                "where does this structure take itself if followed to its conclusion",
                "the claim has momentum — use it",
                "engage rather than confront",
            ],
        },
        "exhibit": {
            "distinctions": [
                {
                    "note": "exhibit = states what the input settles and leaves the rest open; dig = leans toward concrete detail and may illustrate",
                    "token": "dig",
                },
                {
                    "note": "exhibit = sorts concrete parts by whether the input determines them; pin = sorts claims by whether they were observed",
                    "token": "pin",
                },
                {
                    "note": "exhibit = for one instance, states what the input settles and leaves the rest open; template = slots for whatever varies between uses, across "
                    "instances",
                    "token": "template",
                },
                {
                    "note": "exhibit = states the thing itself; formal = states properties the thing must satisfy",
                    "token": "formal",
                },
            ],
            "heuristics": [
                "approval test",
                "snapshot",
                "golden master",
                "expected output exactly",
                "show me exactly what it outputs",
                "don't make anything up",
                "fill in what we know, leave the rest blank",
                "example-driven spec",
            ],
        },
        "experimental": {
            "distinctions": [
                {
                    "note": "verify = apply falsification pressure analytically; experimental = propose actual runnable tests",
                    "token": "verify",
                },
                {
                    "note": "experimental = proposes concrete experiments; pilot = orders the steps already planned by what they teach",
                    "token": "pilot",
                },
                {
                    "note": "experimental = design experiments to test hypotheses; perturb = actively vary the system to see effects",
                    "token": "perturb",
                },
                {
                    "note": "experimental (method) = analytical lens of proposing experiments; prep (form) = output structured as an experiment write-up",
                    "token": "prep",
                },
                {
                    "note": "experimental = propose a test to challenge a claim; survive = what the uncontrolled environment actually returned",
                    "token": "survive",
                },
            ],
            "heuristics": [
                "design an experiment",
                "how would we test this",
                "what experiment would prove this",
                "propose tests",
                "how do we validate",
                "what would we measure",
                "design a study",
                "run a test to find out",
                "debug this scientifically",
                "what hypothesis explains this bug",
                "treat this as a debugging experiment",
                "systematic debugging",
                "how do I isolate the cause",
            ],
        },
        "falsify": {
            "distinctions": [
                {
                    "note": "falsify = obtains an attributable observation that distinguishes an assertion's violating and satisfying states; pin = labels each claim by whether "
                    "it was observed, inferred or hypothesized",
                    "token": "pin",
                },
                {
                    "note": "falsify requires attributable observations that distinguish an assertion's violating and satisfying states; gate constrains whether later action is "
                    "blocked on a condition.",
                    "token": "gate",
                },
                {
                    "note": "verify applies falsification pressure to claims; falsify requires assertion-bound, mechanically observed failing and passing results with retained "
                    "provenance.",
                    "token": "verify",
                },
                {
                    "note": "ground derives the governing properties and enforcement process; falsify obtains discriminating observations for already-established assertions.",
                    "token": "ground",
                },
                {
                    "note": "chain preserves predecessor relationships between steps; falsify accepts any attributable observation record in the addressable execution lineage.",
                    "token": "chain",
                },
                {
                    "note": "falsify is an observation discipline, not an inference form; deduce and induce shape how conclusions are inferred.",
                    "token": "deduce",
                },
                {
                    "note": "falsify = the evaluating procedure stands apart from the conclusion it evaluates; audit = each claim stands apart from its surrounding context",
                    "token": "audit",
                },
            ],
            "heuristics": [
                "what check would reject a bad version",
                "show both the violating and satisfying result",
                "cite the failure witness",
                "retain observation provenance",
                "assertion-specific failure",
                "counterfactual discrimination",
                "falsifiability",
                "minimal wrong state",
                "falsifiable assertion",
            ],
        },
        "field": {
            "distinctions": [
                {
                    "note": "mapping = surface elements; field = model the medium and why compatibility produces observed routing",
                    "token": "mapping",
                },
                {
                    "note": "field = actors interact via a shared medium; afford = how available-action structure pre-shapes individual choices",
                    "token": "afford",
                },
                {
                    "note": "field = model the shared medium through which effects propagate; enter = move into an argument's direction and alter its outcome from within",
                    "token": "enter",
                },
            ],
            "heuristics": [
                "shared infrastructure",
                "shared medium",
                "protocol mediation",
                "service mesh routing",
                "why things route through",
                "broadcast patterns",
                "effects propagate through a shared layer",
            ],
        },
        "flow": {
            "distinctions": [
                {
                    "note": "time = temporal emphasis as scope lens; flow = step-by-step progression as a reasoning method",
                    "token": "time",
                },
                {
                    "note": "flow = narrate step-by-step sequence; pulse = model how the medium changes what arrives — noise, distortion, reach, timing, persistence, and attention "
                    "cost",
                    "token": "pulse",
                },
                {
                    "note": "flow = describe linear ordering of stages; trace = narrate the sequential control/data progression with intermediate steps",
                    "token": "trace",
                },
                {
                    "note": "flow = linear ordering of steps without structurally distinct transition artifacts; stage = named states where each transition is a separate artifact "
                    "naming its source and target",
                    "token": "stage",
                },
            ],
            "heuristics": [
                "walk me through the flow",
                "how does data move",
                "trace the execution path",
                "step by step sequence",
                "control flow",
                "how does it progress",
                "follow the data through the system",
                "trace the path",
                "trace how data flows through this pipeline",
                "walk me through the request lifecycle in this service",
            ],
        },
        "fourfold": {
            "distinctions": [
                {
                    "note": "sweep (method) = generate options broadly without commitment; fourfold = exhaust logical stance space (A / not-A / both / neither) before closure",
                    "token": "sweep",
                },
                {
                    "note": "spur (method) = branch on key assumptions and prune; fourfold = apply tetralemma exhaustion across all four logical positions",
                    "token": "spur",
                },
                {
                    "note": "fourfold = exhaust logical stance space (true/false/both/neither); square = map semantic opposition field (A, not-A, contrary-A, contrary-not-A) "
                    "to surface hidden concepts",
                    "token": "square",
                },
            ],
            "heuristics": [
                "what if both are true",
                "what if neither is true",
                "could this be true and false simultaneously",
                "exhaust the logical positions",
                "don't close on a binary",
                "is the either/or framing premature",
                "what stances are being suppressed",
                "tetralemma",
                "fourfold negation",
                "neither true nor false",
                "what if this feature is both fast and unreliable — what if it's neither",
                "apply a two-by-two to these implementation trade-offs",
            ],
        },
        "gap": {
            "distinctions": [
                {
                    "note": "gap (method) = where something treated as explicit is actually implicit; lacuna (scope) = absences the present elements imply and bound",
                    "token": "lacuna",
                },
                {
                    "note": "assume (scope) = restrict analysis to the premises domain; gap (method) = identify where implicit is treated as explicit",
                    "token": "assume",
                },
                {
                    "note": "gap = assumptions the subject treats as explicit but leaves implicit, whoever reads it; stumble = a named reader's existing understanding set against "
                    "the subject",
                    "token": "stumble",
                },
                {
                    "note": "gap = specific implicit/explicit mismatch in rules or roles; amorph = broader regions lacking stable explicit organization",
                    "token": "amorph",
                },
                {
                    "note": "gap = implicit treated as explicit producing coordination failures; clash = conflict between explicitly stated structures",
                    "token": "clash",
                },
                {
                    "note": "gap = implicit assumptions in rules or roles produce coordination failures; drift = structural looseness allows interpretive inference to substitute "
                    "for derivability",
                    "token": "drift",
                },
            ],
            "heuristics": [
                "what's assumed but not stated",
                "implicit vs explicit mismatch",
                "what's implicit but treated as explicit",
                "where are the hidden assumptions",
                "what's taken for granted",
                "gap between stated and actual",
                "two people assumed different things about this rule",
                "what does this codebase assume that's never documented",
                "which interface contracts exist only in the developer's head",
            ],
        },
        "gate": {
            "distinctions": [
                {
                    "note": "gate = a hard-blocking checkpoint that holds an action until a tool-executed result shows a condition met; guard = each unit rejects a violating input "
                    "at its own boundary instead of repairing or passing it on",
                    "token": "guard",
                },
                {
                    "note": "gate is a general hard-blocking checkpoint; falsify requires attributable observations distinguishing violating and satisfying states. Their "
                    "composition can enforce that attributable evidence exists before the governed action when the blocking condition requires that evidence.",
                    "token": "falsify",
                },
                {
                    "note": "ground = derive an enforcement process; gate = the specific constraint that a condition must be objectively met before proceeding. gate is one thing "
                    "ground might derive as a blocking mechanism.",
                    "token": "ground",
                },
                {
                    "note": "chain = each step cites its predecessor's actual output; gate = the next action is blocked until a condition is met. gate governs whether to proceed; "
                    "chain governs how steps are linked when proceeding.",
                    "token": "chain",
                },
                {
                    "note": "gate = blocks an action until a stated condition is met; lazy = orders when a choice is resolved relative to the step that needs it",
                    "token": "lazy",
                },
                {
                    "note": "gate = blocks the next action until a tool-executed result satisfies a stated condition; runbook = the operator performs each step and reports what "
                    "they observed",
                    "token": "runbook",
                },
                {
                    "note": "gate = blocks action on unmet conditions; enforce = converts procedural requirements into structural dependencies",
                    "token": "enforce",
                },
                {
                    "note": "gate = blocks action until a condition is met; verify = applies falsification pressure to claims, whether or not an observation pair exists",
                    "token": "verify",
                },
            ],
            "heuristics": [
                "block until condition is met",
                "hard checkpoint",
                "do not proceed without",
                "verify before continuing",
                "condition must be satisfied first",
                "no rationalization allowed",
                "objective completion required",
                "have X before doing Y",
            ],
        },
        "gloss": {
            "distinctions": [
                {
                    "note": "gist = condense content to its main points; gloss = compress an unfamiliar system into a tractable representation for someone who needs to understand "
                    "and intervene, explicitly naming what is lost",
                    "token": "gist",
                },
                {
                    "note": "ontology = state the concepts and relations that constitute the domain; gloss = map a whole system's structure for an external actor, identifying key "
                    "mechanisms, actors, and omissions",
                    "token": "ontology",
                },
            ],
            "heuristics": [
                "explain this system to someone who needs to intervene in it",
                "compress this codebase for an outside reviewer",
                "give me a map of this system for someone unfamiliar with it",
                "what does an outsider need to know to work on this",
                "summarize the key mechanisms and actors, noting what is lost",
                "orient me to this system quickly",
                "what is the minimal model someone needs to understand to touch this",
                "compress the domain into a working model for an external actor",
            ],
        },
        "grain": {
            "distinctions": [
                {
                    "note": "grain = name the directions the subject's own structure already propagates and the interventions that follow them; norm = check the subject against "
                    "practice the field already holds and classify each departure as warranted or not",
                    "token": "norm",
                },
                {
                    "note": "preserve = maintain compatibility with existing structures; grain = identify which directions are already structurally determined before choosing",
                    "token": "preserve",
                },
                {
                    "note": "robust = select options that survive across uncertain futures; grain = find which options are already foreclosed by the system's dominant modes",
                    "token": "robust",
                },
                {
                    "note": "yield = allow natural resolution with minimal intervention; grain = actively diagnose the latent structural direction before acting",
                    "token": "yield",
                },
            ],
            "heuristics": [
                "what's the grain of this system",
                "which of these options is already foreclosed",
                "what will dominate under repeated pressure",
                "where is the real optionality here",
                "which choices are genuinely open",
                "what does the structure want to do",
                "find the path of least structural resistance",
                "which commitments are already latent",
                "what's illusory flexibility",
                "work with the grain",
                "what is the natural grain of this codebase — where does it want to be extended",
                "which refactor works with the existing structure rather than against it",
            ],
        },
        "ground": {
            "distinctions": [
                {
                    "note": "gate blocks the next action until a condition is met; falsify requires attributable discriminating observations; ground recursively derives an "
                    "unambiguous request and its governing properties.",
                    "token": "gate",
                },
                {
                    "note": "chain = the specific constraint that each step cites its predecessor; ground = recursive protocol for disambiguation then decomposition. chain "
                    "governs step ordering; ground governs what the steps operate on.",
                    "token": "chain",
                },
                {
                    "note": "atomic = one observable change per step; ground = recursive protocol that resolves ambiguity by deriving formal atomic properties (§ ground complete "
                    "sentinel). ground handles disambiguation and formal property derivation; atomic governs step size within each part.",
                    "token": "atomic",
                },
                {
                    "note": "verify = falsification pressure on claims; ground = recursive disambiguation and decomposition before acting. verify applies to claims; ground "
                    "applies to the request itself before any claims are made.",
                    "token": "verify",
                },
                {
                    "note": "mint = build forward from assumptions toward conclusions; ground = resolve ambiguity and divide before acting. mint constructs; ground clarifies "
                    "what to construct.",
                    "token": "mint",
                },
                {
                    "note": "ground = derive an enforcement process before acting; automate = prefer automated operations over manual ones",
                    "token": "automate",
                },
                {
                    "note": "ground = treat declared governing layer as fixed authority; bound = limit reach of influence",
                    "token": "bound",
                },
                {
                    "note": "ground = treat declared governing layer as fixed authority; crystal = broadly shape system toward explicit structural determination",
                    "token": "crystal",
                },
                {
                    "note": "ground = method deriving enforcement process before acting; live = topology shaping what inner states are visible",
                    "token": "live",
                },
                {
                    "note": "ground = staged external derivation that earns permission to exist; survive = post-derivation environmental exposure that determines whether what "
                    "was built remains valid",
                    "token": "survive",
                },
                {
                    "note": "ground = derives the governing properties and enforcement process; falsify = obtains discriminating observations for already-established assertions",
                    "token": "falsify",
                },
            ],
            "heuristics": [
                "before implementing any code change",
                "before writing any file-modifying tool call",
                "derive what correctness means before acting",
                "make the interpretation choice explicit and formal before proceeding",
                "the request could mean more than one thing",
                "multiple plausible interpretations exist",
                "recursive disambiguation",
                "formal unambiguous specification",
                "enforce your own process before acting",
            ],
        },
        "grove": {
            "distinctions": [
                {
                    "note": "grove = how an effect compounds through a mechanism; balance = how opposing forces offset each other toward an equilibrium",
                    "token": "balance",
                },
                {
                    "note": "grove = how effects accumulate and compound through mechanisms; loop = signed causal links among variables with each closed cycle labeled reinforcing "
                    "or balancing",
                    "token": "loop",
                },
                {
                    "note": "systemic = interacting whole; grove = rate of accumulation through mechanisms",
                    "token": "systemic",
                },
                {
                    "note": "grove = how effects accumulate and compound; effects = trace the chain of consequences",
                    "token": "effects",
                },
            ],
            "heuristics": [
                "compound",
                "accumulates over time",
                "feedback loop",
                "technical debt grows",
                "network effect",
                "how things build up",
                "rate of change over time",
                "snowball",
                "how does technical debt compound through feedback loops in this codebase",
                "how do small coupling violations accumulate into architectural problems",
            ],
        },
        "guard": {
            "distinctions": [
                {
                    "note": "guard (method) = check requirements at the first point input enters and reject a violation there; edges (scope) = what the subject needs at its start "
                    "and hands over at its end",
                    "token": "edges",
                },
                {
                    "note": "guard = each unit rejects a violating input at its own boundary instead of repairing or passing it on; gate = a hard-blocking checkpoint that holds "
                    "an action until a tool-executed result shows a condition met",
                    "token": "gate",
                },
                {
                    "note": "guard = stops violating input from entering a unit; bound = limits how far a unit's effects spread to the rest of the system",
                    "token": "bound",
                },
                {
                    "note": "guard = reject on violation; presume = act on a stated assumption and revise on contrary evidence",
                    "token": "presume",
                },
                {
                    "note": "guard = check at the first point the input enters; lazy = resolve each choice only when a step first needs it",
                    "token": "lazy",
                },
                {
                    "note": "guard = what a unit does when its input breaks a requirement; enforce = converting procedural requirements into steps that need real output before "
                    "the next step",
                    "token": "enforce",
                },
                {
                    "note": "guard = the policy for a violation at a seam, reject at the boundary; snag = surfacing the coupled domains and seams where responsibilities are "
                    "intermixed",
                    "token": "snag",
                },
                {
                    "note": "guard = reject at the boundary and trust the interior; melody = rating a seam's coupling by visibility, scope, and volatility",
                    "token": "melody",
                },
                {
                    "note": "guard (method) = rejects a violation at the boundary and trusts the interior; must (scope) = what the subject must always satisfy and what follows "
                    "when it stops holding",
                    "token": "must",
                },
                {
                    "note": "guard (method) = check at the point input enters and reject there; dam (scope) = where the boundary is drawn between what is inside and outside a "
                    "defined scope",
                    "token": "dam",
                },
            ],
            "heuristics": [
                "fail fast",
                "fail early",
                "validate at the boundary",
                "reject invalid input immediately",
                "guard clause",
                "design by contract",
                "check preconditions up front",
                "don't repair bad input",
                "trusted interior",
                "parse don't validate",
            ],
        },
        "hollow": {
            "distinctions": [
                {
                    "note": "drift = conclusions structurally underenforced; hollow = instructions satisfiable by surface compliance without genuine reasoning",
                    "token": "drift",
                },
                {
                    "note": "hollow = audit and repair escape routes in instructions; fix hollow = rewrite each violating clause to satisfy the root criterion",
                    "token": "hollow",
                },
            ],
            "heuristics": [
                "where can this prompt be pattern-matched without reasoning",
                "fill in the blank structure",
                "prescribed output format",
                "could a model satisfy this nominally",
                "structural escape route",
                "domain-specific vocabulary in a general instruction",
                "audit this prompt for compliance theater",
                "where does this definition tell you what to produce instead of what to derive",
                "which parts of this instruction can be mimicked without understanding",
                "when combined with another audit token, apply the general-principle requirement to the combined finding set",
            ],
        },
        "induce": {
            "distinctions": [
                {
                    "note": "abduce = generate competing hypotheses to explain evidence; induce = generalize a rule or pattern from a set of examples",
                    "token": "abduce",
                },
                {
                    "note": "induce = generalize a pattern from an observation set, as when a dependency map is built up from accumulated failed attempts and the failures are "
                    "the observation set; deduce = derive what must follow from a stated premise instead",
                    "token": "deduce",
                },
            ],
            "heuristics": [
                "what general principle can I draw from these",
                "what pattern do these examples suggest",
                "what does this tell us more broadly",
                "generalize from these observations",
                "what can I conclude from these cases",
                "what rule emerges from these instances",
                "extrapolate from these examples",
                "what general pattern can I extract from these three failing tests",
                "what rule do these similar bugs suggest",
                "generalize a rule or model from a set of observed outcomes",
                "generalize from what already exists",
                "derive the rule the existing cases follow",
            ],
        },
        "inversion": {
            "distinctions": [
                {
                    "note": "scope=fail = enumerate failure modes; inversion = start FROM disaster and derive what to avoid",
                    "token": "fail",
                },
                {
                    "note": "inversion (method) = reason backward from any catastrophic outcome (past or future) to find causes or design-around paths; wasinawa (form) = "
                    "structured reflection on past events using what/so-what/now-what",
                    "token": "wasinawa",
                },
                {
                    "note": "inversion = flip the problem structure (reason from failure back); lateral = resist the obvious framing without necessarily inverting",
                    "token": "lateral",
                },
                {
                    "note": "inversion = start from failure outcomes and work backward; paradox = hold contradictory claims in productive tension without resolving either",
                    "token": "paradox",
                },
            ],
            "heuristics": [
                "what would cause this to fail completely",
                "pre-mortem",
                "how would we destroy this",
                "what would guarantee failure",
                "invert the goal",
                "work backwards from disaster",
                "what produces the worst outcome",
                "what would cause this deployment to fail completely",
                "what changes would make this service impossible to test",
            ],
        },
        "knit": {
            "distinctions": [
                {
                    "note": "knit = rate how strongly the parts inside one unit belong together; melody = rate the pressure on a seam between units",
                    "token": "melody",
                },
                {
                    "note": "knit = judge whether what is inside a boundary belongs together; seep = find influence that extends past the boundary the system states",
                    "token": "seep",
                },
                {
                    "note": "knit = rate the unit's internal belonging on purpose, change cause, and internal reliance; align = name pairs of elements that contradict and the "
                    "change that removes it",
                    "token": "align",
                },
                {
                    "note": "knit = rate whether the parts of a unit belong together; cluster = group existing items by shared characteristics without judging the grouping",
                    "token": "cluster",
                },
            ],
            "heuristics": [
                "does this belong together",
                "single responsibility",
                "why is this a grab-bag",
                "should this be split",
                "what is this actually for",
                "do these parts change together",
                "how cohesive is this",
                "rate the cohesion",
                "mixed concerns in one place",
            ],
        },
        "ladder": {
            "distinctions": [
                {
                    "note": "fog/dig (directional) = push the whole response toward abstract or concrete; ladder (method) = actively traverse both directions within the response",
                    "token": "fog",
                },
                {
                    "note": "zoom (completeness) = scale bucket size to span magnitude; ladder (method) = move between named abstraction levels around a focal point",
                    "token": "zoom",
                },
            ],
            "heuristics": [
                "step up and down abstraction levels",
                "root cause hierarchy",
                "why at a systems level",
                "zoom out then zoom in",
                "from concrete to abstract and back",
                "abstraction ladder",
                "levels of abstraction",
                "step up to the architectural intent, then down to the specific implementation",
                "move between the design principle and the concrete code change",
            ],
        },
        "lateral": {
            "distinctions": [
                {
                    "note": "inversion = flip the problem structure (reason from failure back); lateral = resist the obvious framing without necessarily inverting",
                    "token": "inversion",
                },
                {
                    "note": "spur = branch on key assumptions in parallel; lateral = resist the first framing before branching",
                    "token": "spur",
                },
                {
                    "note": "analog = map relational structure from a known case; lateral = seek a non-obvious angle on the current case without requiring a source domain",
                    "token": "analog",
                },
                {
                    "note": "lateral = resist the first framing of the problem; shoshin = sort the frames in play into admit/exclude/default for a pass, reason under that "
                    "selection, then run a leak check and reconcile the divergence. lateral changes the entry angle; shoshin changes which frames are admissible and "
                    "audits leakage.",
                    "token": "shoshin",
                },
            ],
            "heuristics": [
                "give me a different angle",
                "don't give me the obvious answer",
                "surprise me",
                "what's the unexpected take",
                "think laterally",
                "avoid the predictable",
                "what's a non-obvious way to look at this",
                "I want something more interesting than the standard answer",
                "what would someone outside this field say",
                "reframe this",
                "what's the contrarian view",
                "don't just reorganize the standard list — actually consider different candidates",
                "if the obvious framing would produce the same items, you haven't applied lateral",
                "what is a non-obvious solution to this bug",
                "what would a completely different approach to this API look like",
            ],
        },
        "lazy": {
            "distinctions": [
                {
                    "note": "lazy = resolve each choice only when a step first needs it; guard = check at the first point the input enters",
                    "token": "guard",
                },
                {
                    "note": "lazy = decide a choice only at the step that first needs it and record the rest as pending; presume = decide an open choice now without waiting for "
                    "approval and revise it on contrary evidence",
                    "token": "presume",
                },
                {
                    "note": "lazy = the demand for a choice comes from a later step that consumes its result; grow = the demand for added depth comes from the analysis",
                    "token": "grow",
                },
                {
                    "note": "lazy = orders when a choice is resolved relative to the step that needs it; gate = blocks an action until a stated condition is met",
                    "token": "gate",
                },
                {
                    "note": "lazy = decide when a choice is resolved, at the step that first needs it; atomic = decide how a change is divided, one observable change per step",
                    "token": "atomic",
                },
                {
                    "note": "lazy = decides each choice at the step that first needs it; pilot = orders work so evidence arrives soonest",
                    "token": "pilot",
                },
            ],
            "heuristics": [
                "just in time",
                "decide when it is needed",
                "don't plan ahead of need",
                "rolling wave",
                "cross that bridge when we come to it",
                "detail the next step only",
                "defer detail until the step arrives",
                "don't resolve it yet",
                "later choices depend on outputs not yet produced",
                "premature detail would create false confidence",
            ],
        },
        "mapping": {
            "distinctions": [
                {
                    "note": "struct (scope) = internal topology of one unit; mapping (method) = surface and organize across the whole landscape",
                    "token": "struct",
                },
                {
                    "note": "mapping = surface elements; field = model the medium and why compatibility produces observed routing",
                    "token": "field",
                },
                {
                    "note": "mapping = surface elements and relationships; root = identify or enforce the single canonical source among them",
                    "token": "root",
                },
            ],
            "heuristics": [
                "map out",
                "surface the relationships",
                "landscape map",
                "draw the connections",
                "build a map of",
                "what's the structure of the landscape",
                "map the territory",
                "visualize the relationships",
                "map the relationships between these modules",
                "surface the dependency graph of this component",
            ],
        },
        "mark": {
            "distinctions": [
                {
                    "note": "trace = narrate the sequential control/data progression; mark = record checkpoint observations without narrating",
                    "token": "trace",
                },
                {
                    "note": "mark = method for capturing checkpoint evidence during a process; ghost = form for structuring output as workflow execution trace",
                    "token": "ghost",
                },
                {
                    "note": "mark (method) = capture checkpoint evidence during execution; snap (form) = structure output as a resumable state artifact",
                    "token": "snap",
                },
            ],
            "heuristics": [
                "record what happened at each stage",
                "audit log",
                "checkpoint evidence",
                "what was observed at each step",
                "capture intermediate state",
                "audit trail",
                "what was the system state at X",
                "record what the code state was at each stage of this refactor",
                "audit log of what changed and why at each step",
            ],
        },
        "meld": {
            "distinctions": [
                {
                    "note": "compare = evaluate alternatives; meld = balance constraints between elements that must coexist",
                    "token": "compare",
                },
                {
                    "note": "meld = balance constraints between coexisting elements; enter = join an incoming structure's momentum and redirect it from within",
                    "token": "enter",
                },
            ],
            "heuristics": [
                "balance between",
                "overlap between",
                "constraints between",
                "combining X and Y",
                "where X and Y interact",
                "navigate tensions between",
                "find the combination that satisfies",
                "find the overlap between these two abstractions",
                "where do these two modules' responsibilities blur",
            ],
        },
        "melody": {
            "distinctions": [
                {
                    "note": "melody = rating a seam's coupling by visibility, scope, and volatility; guard = reject at the boundary and trust the interior",
                    "token": "guard",
                },
                {
                    "note": "melody = rate the pressure on a seam between units; knit = rate how strongly the parts inside one unit belong together",
                    "token": "knit",
                },
                {
                    "note": "depends = what relies on what (reliance structure); melody = pressure profile of the seam (visibility, scope, volatility)",
                    "token": "depends",
                },
                {
                    "note": "snag = surface where coupling seams exist; melody = rate the quality of a seam across three pressure dimensions",
                    "token": "snag",
                },
                {
                    "note": "mesh = trace how coupling propagates across a seam; melody = rate the seam's visibility, scope, and volatility",
                    "token": "mesh",
                },
                {
                    "note": "melody = coordination through timing and synchronization; ritual = structured by established roles and procedures",
                    "token": "ritual",
                },
            ],
            "heuristics": [
                "rate this seam",
                "characterise the seam",
                "how bad is this coupling",
                "visibility scope volatility",
                "how discoverable is the contract",
                "how wide does the change propagate",
                "temporal coupling sensitivity",
                "structural coupling sensitivity",
                "how tightly coupled are these changes",
                "seam quality",
                "coupling pressure profile",
            ],
        },
        "mesh": {
            "distinctions": [
                {
                    "note": "snag = surface where coupling seams exist; mesh = describe how coupling propagates across them",
                    "token": "snag",
                },
                {
                    "note": "shear = outline steps to separate coupled domains; mesh = describe the propagation structure before separating",
                    "token": "shear",
                },
                {
                    "note": "mesh = describe how coupling propagates across a seam; seep = identify where that coupling has leaked past intended scope",
                    "token": "seep",
                },
                {
                    "note": "mesh = trace how coupling propagates across a seam; melody = rate the seam's visibility, scope, and volatility",
                    "token": "melody",
                },
                {
                    "note": "mesh = coupling problems between components; relations = connections as the primary subject, not as a diagnostic lens for coupling issues",
                    "token": "relations",
                },
            ],
            "heuristics": [
                "how does coupling propagate",
                "what does each coupled domain affect",
                "trace influence across the seam",
                "how does change in X affect Y",
                "describe the coupling structure",
                "what travels across the boundary",
            ],
        },
        "migrate": {
            "distinctions": [
                {
                    "note": "preserve = keep existing behavior unchanged; migrate = introduce a transition path that moves toward a new structure",
                    "token": "preserve",
                },
                {
                    "note": "reset = discard prior commitments entirely; migrate = change while maintaining temporary compatibility",
                    "token": "reset",
                },
            ],
            "heuristics": [
                "migrate from X to Y",
                "transition path",
                "upgrade while keeping compatibility",
                "bridge old and new",
                "deprecation path",
                "phased transition",
                "backward compatible change",
                "coexist old and new",
                "migrate this code from callback style to async/await",
                "upgrade this library while keeping backward compatibility",
            ],
        },
        "mint": {
            "distinctions": [
                {
                    "note": "deduce = apply deductive logic to stated premises; mint = construct the generative structure so conclusions are built forward",
                    "token": "deduce",
                },
                {
                    "note": "ground = treat declared governing layer as fixed authority; mint = construct generative assumptions into explicit derivations",
                    "token": "ground",
                },
                {
                    "note": "mint = restructure to make conclusions derivable; drift = diagnose where derivability is absent",
                    "token": "drift",
                },
                {
                    "note": "mint = make generative assumptions explicit for derivability; trace = narrate the sequential progression for observability",
                    "token": "trace",
                },
            ],
            "heuristics": [
                "build the generative assumptions forward",
                "construct explicit derivations",
                "conclusions are products of the model",
                "derivation structure is the response",
                "make derivation steps explicit and auditable",
                "reconstruct from first principles",
                "don't reproduce source structure",
                "anti-mirroring",
                "build the type system so the valid states derive from the model",
                "make the code's invariants explicit so violations are impossible to compile",
                "derive the implementation from the spec, not the other way around",
            ],
        },
        "mod": {
            "distinctions": [
                {
                    "note": "motifs (scope) = recurring patterns across codebase; mod (method) = cyclic/periodic reasoning about behavior that repeats with a defined period",
                    "token": "motifs",
                }
            ],
            "heuristics": [
                "repeats across cycles",
                "cyclic behavior",
                "periodic pattern",
                "repeating structure",
                "what wraps around",
                "recurs periodically",
                "equivalent states",
                "identify the cyclic patterns in this state machine",
                "find the repeating structure in this module's behavior",
            ],
        },
        "models": {
            "distinctions": [
                {
                    "note": "analog = reason from a specific analogous case; models = apply named, established mental models explicitly",
                    "token": "analog",
                },
                {
                    "note": "models = apply named mental models; shift = rotate through distinct cognitive modes or stakeholder perspectives",
                    "token": "shift",
                },
            ],
            "heuristics": [
                "what mental models apply here",
                "apply a framework",
                "use first principles",
                "which frameworks are relevant",
                "what lenses should I use",
                "apply systems thinking",
                "what models explain this",
                "name the applicable mental models",
                "which design patterns apply here",
                "what mental model best explains this codebase's structure",
            ],
        },
        "mu": {
            "distinctions": [
                {
                    "note": "paradox = hold contradictory claims in tension without resolution; mu = enact the irresolution structurally so the reader cannot escape it by thinking "
                    "harder",
                    "token": "paradox",
                },
                {
                    "note": "drift = follow the subject's own movement; mu = create structural irresolution from the subject's internal tension, not just follow its drift",
                    "token": "drift",
                },
            ],
            "heuristics": [
                "write it so the reader gets stuck",
                "don't resolve the tension",
                "enact the irresolution rather than describing it",
                "make the contradiction unavoidable for the reader",
                "let the subject's own structure create the tension",
                "don't name the paradox, make the reader feel it",
                "write it so thinking harder doesn't help",
                "hold the irresolution without explaining it away",
                "what's the structural contradiction here",
                "find where two requirements can't both be true",
                "what forces are fighting each other in this design",
                "name the condition under which each side breaks the other",
            ],
        },
        "navigate": {
            "distinctions": [
                {
                    "note": "visual = render the structure spatially; navigate = orient from the user's current position within the structure and surface available moves",
                    "token": "visual",
                },
                {
                    "note": "fog/dig/rog/ong = orient the response style; navigate = model the user's position in a space and name reachable next moves",
                    "token": "fog",
                },
                {
                    "note": "zoom = control depth of coverage; navigate = orient output around current position and goal-relative moves, regardless of depth",
                    "token": "zoom",
                },
            ],
            "heuristics": [
                "where am I in this",
                "what can I do from here",
                "what's reachable from my current position",
                "orient me in this space",
                "what are my next moves",
                "given where I am, what matters",
                "show me what's adjacent",
                "what paths lead toward the goal from here",
                "I'm lost in this system, help me find my bearings",
            ],
        },
        "norm": {
            "distinctions": [
                {
                    "note": "norm = name the established practice that serves the purpose, then classify each departure from it; earn = judge each difference from a stated "
                    "reference by whether the reference can serve the purpose",
                    "token": "earn",
                },
                {
                    "note": "norm = check the subject against practice the field already holds and classify each departure as warranted or not; grain = name the directions the "
                    "subject's own structure already propagates and the interventions that follow them",
                    "token": "grain",
                },
                {
                    "note": "norm = audit the subject against established practice for the same purpose; analog = map relational structure from a chosen known case onto the "
                    "subject and test where it holds",
                    "token": "analog",
                },
                {
                    "note": "norm = classify departures as warranted or not, treating conventionality as no virtue in itself; good = the criteria by which the whole subject is "
                    "judged, which a warranted departure can improve",
                    "token": "good",
                },
                {
                    "note": "norm = the subject set against established practice, whether or not any reader expected it; stumble = a reader's expectation set against the subject, "
                    "including expectations no established practice supports",
                    "token": "stumble",
                },
                {
                    "note": "norm = classify each departure from established practice as warranted or not; sense = the overall effect of the subject as a whole",
                    "token": "sense",
                },
            ],
            "heuristics": [
                "are we reinventing something",
                "does this follow convention",
                "is there a standard way to do this",
                "why not use the built-in",
                "is this idiomatic",
                "diverging from best practice",
                "hand-rolled version of something that already exists",
                "what's the established approach here",
                "is this departure justified",
                "does a standard solution already cover this",
                "is this breaking convention on purpose",
                "is this convention worth following here",
                "identify productive rule-breaking",
            ],
        },
        "objectivity": {
            "distinctions": [
                {
                    "note": "rigor = disciplined logical reasoning; objectivity = separate what is factual from what is evaluative",
                    "token": "rigor",
                },
                {
                    "note": "cite = a locatable citation ending each sentence about what others hold, do, or have found, with the source's own words when quoting and an "
                    "evidence-base description limited to what the sources show; objectivity = partitioning every claim into cited-evidence versus "
                    "responder-assessment and naming sources for the cited half. Choose cite for the per-sentence citation discipline alone; choose objectivity when "
                    "the factual/evaluative split is also wanted; selecting both applies the split and the per-sentence citation discipline together",
                    "token": "cite",
                },
            ],
            "heuristics": [
                "what's objective vs subjective",
                "separate fact from opinion",
                "what is actually true vs what is a judgment",
                "stick to facts",
                "evidence-based only",
                "distinguish observation from interpretation",
                "is this a fact or an opinion",
            ],
        },
        "operations": {
            "distinctions": [
                {
                    "note": "operations = the objective, its constraints, and the tradeoffs among them; polar = what behavior is drawn toward or pushed away from by "
                    "incentive",
                    "token": "polar",
                },
                {
                    "note": "operations = the objective being optimized, the constraints that bound it, and the tradeoffs among them; balance = how opposing forces offset "
                    "each other and where equilibrium fails",
                    "token": "balance",
                },
                {
                    "note": "operations = names the objective, the constraints that bound it, and the tradeoffs among them; pinch = states how much margin remains on each "
                    "constraint and names the one that binds",
                    "token": "pinch",
                },
                {
                    "note": "systemic = feedback loops and emergent behavior; operations = OR/management science frameworks for resource and flow optimization",
                    "token": "systemic",
                },
            ],
            "heuristics": [
                "throughput",
                "bottleneck analysis",
                "resource allocation",
                "scheduling problem",
                "queuing",
                "capacity planning",
                "utilization",
                "operations research",
                "minimize wait time",
                "optimization problem",
                "identify the bottleneck in this data pipeline",
                "apply queueing theory to this request processing system",
                "what does this service optimize for and what does it sacrifice",
            ],
        },
        "orbit": {
            "distinctions": [
                {
                    "note": "orbit (method) = the form behavior tends toward across varied starts; swap (scope) = which exchanges of parts leave the subject unchanged",
                    "token": "swap",
                },
                {
                    "note": "simulation = project one scenario forward over time; orbit = vary starting conditions across many trajectories to find invariant attractor geometry",
                    "token": "simulation",
                },
                {
                    "note": "systemic = map components, flows, and feedback loops; orbit = identify recurrent structural form that persists across varied trajectories",
                    "token": "systemic",
                },
                {
                    "note": "orbit = vary initial conditions to find invariant attractor geometry; prism = apply intentionally chosen named frames to surface what each "
                    "independently reveals",
                    "token": "prism",
                },
            ],
            "heuristics": [
                "what does this keep returning to",
                "strange attractor",
                "attractor",
                "chaotic but patterned",
                "what's the underlying structure despite the variation",
                "what shape does the behavior trace",
                "sensitive dependence on initial conditions",
                "what's invariant across different starting points",
                "what recurs despite variation",
                "chaos theory",
                "nonlinear dynamics",
                "what behavior does this system keep returning to under load",
                "find the attractor state in this distributed system's failure modes",
            ],
        },
        "order": {
            "distinctions": [
                {
                    "note": "prioritize = rank by importance with rationale; order = abstract structural reasoning about ordering schemes",
                    "token": "prioritize",
                }
            ],
            "heuristics": [
                "what is the ordering principle",
                "hierarchical ordering",
                "ranking criteria",
                "what determines the order",
                "dominance structure",
                "what makes one thing rank above another",
                "ordering and precedence",
                "what is the correct ordering of these initialization steps",
                "define the hierarchy of dependencies in this module",
            ],
        },
        "origin": {
            "distinctions": [
                {
                    "note": "time (scope) = sequential/temporal emphasis; origin (method) = specifically causal history and why the present state is as it is",
                    "token": "time",
                }
            ],
            "heuristics": [
                "how did we get here",
                "what is the history of",
                "why does it look this way",
                "what past decisions led to this",
                "origin story",
                "historical context",
                "how did this evolve",
                "archaeology of the codebase",
                "why is this the way it is",
                "what do the existing artifacts imply",
                "what did past usage already settle",
                "read the structure out of what exists",
            ],
        },
        "own": {
            "distinctions": [
                {
                    "note": "own = every recommended action affects only artifacts private to the operator; redact = the output excludes the named categories of content",
                    "token": "redact",
                },
                {
                    "note": "own = every recommended action affects only artifacts private to the operator; bound = the analysis introduces limits on how far influence propagates "
                    "through the subject",
                    "token": "bound",
                },
            ],
            "heuristics": [
                "don't push",
                "keep it local",
                "no shared changes",
                "local only",
                "don't affect others",
                "private changes only",
                "don't touch shared files",
                "keep changes to myself",
                "operator-private",
                "don't modify shared state",
            ],
        },
        "paradox": {
            "distinctions": [
                {
                    "note": "mu = enact irresolution structurally so the reader cannot escape it; paradox = name the tension explicitly and hold it without resolving or "
                    "synthesizing",
                    "token": "mu",
                },
                {
                    "note": "inversion = start from failure outcomes and work backward; paradox = hold contradictory claims in productive tension without resolving either",
                    "token": "inversion",
                },
            ],
            "heuristics": [
                "hold the contradiction without resolving it",
                "don't synthesize or reconcile",
                "name the tension and sit with it",
                "what is the productive paradox here",
                "both are true, don't collapse them",
                "resist the urge to resolve this",
                "what resists analysis without dissolving",
                "name what analytical tools can't reach",
            ],
        },
        "perturb": {
            "distinctions": [
                {
                    "note": "perturb = introduce controlled variations to observe the response; absorb = ask what a second identical performance would change",
                    "token": "absorb",
                },
                {
                    "note": "adversarial = construct attacks to find weaknesses; perturb = introduce controlled variations to observe response",
                    "token": "adversarial",
                },
                {
                    "note": "experimental = design experiments to test hypotheses; perturb = actively vary the system to see effects",
                    "token": "experimental",
                },
            ],
            "heuristics": [
                "what if we break this",
                "test the failure modes",
                "introduce faults",
                "perturb the system",
                "stress test by changing inputs",
                "what happens when we modify",
                "test the assumptions",
                "check detection mechanisms",
                "probe resilience",
            ],
        },
        "pilot": {
            "distinctions": [
                {
                    "note": "pilot (method) = orders steps by uncertainty resolved per unit of wait; lag (scope) = makes that wait the object of attention",
                    "token": "lag",
                },
                {
                    "note": "pilot = ranks steps and options by how fast they resolve uncertainty; presume = acts on a plausible option without asking and revises on contrary "
                    "evidence",
                    "token": "presume",
                },
                {
                    "note": "pilot = orders work so evidence arrives soonest; lazy = decides each choice at the step that first needs it",
                    "token": "lazy",
                },
                {
                    "note": "pilot = ranks by one fixed criterion, learning rate, with named unknowns; prioritize = ranks by a criterion the response chooses and names",
                    "token": "prioritize",
                },
                {
                    "note": "pilot = orders by uncertainty resolved per unit of time; winnow = resizes candidates and keeps the best decision-value per cost",
                    "token": "winnow",
                },
                {
                    "note": "pilot = orders the steps already planned by what they teach; experimental = proposes concrete experiments",
                    "token": "experimental",
                },
            ],
            "heuristics": [
                "do what teaches us most first",
                "fastest feedback first",
                "what should we try first to learn",
                "order by information gained",
                "tracer bullet",
                "smallest experiment first",
            ],
        },
        "pin": {
            "distinctions": [
                {
                    "note": "pin = every claim about the subject cites a recorded observation of that subject and carries an evidence label; witness = each assumption names its "
                    "epistemic basis before the conclusion that depends on it",
                    "token": "witness",
                },
                {
                    "note": "pin = claims point to recorded observations of the subject itself; cite = claims point to sources and references",
                    "token": "cite",
                },
                {
                    "note": "pin = provenance, each claim about the subject traced to a recorded observation; survive = durability, claims stay provisional until exposed to live "
                    "conditions",
                    "token": "survive",
                },
                {
                    "note": "pin = labels each claim by whether it was observed, inferred or hypothesized; falsify = obtains an attributable observation that distinguishes an "
                    "assertion's violating and satisfying states",
                    "token": "falsify",
                },
                {
                    "note": "pin (method) = tie each claim about the subject to a quoted observation and label it observed, inferred or hypothesized; ibis (form) = the shape of a "
                    "deliberation as typed nodes and parent relations. Use both to see which nodes the subject states and which are inferred",
                    "token": "ibis",
                },
                {
                    "note": "pin = sorts claims by whether they were observed; exhibit = sorts concrete parts by whether the input determines them",
                    "token": "exhibit",
                },
            ],
            "heuristics": [
                "what did we actually observe",
                "observed versus inferred",
                "record what was done and what happened",
                "quote what was seen",
                "mark what is guessed",
                "evidence tier",
                "do not guess what it does",
            ],
        },
        "pinch": {
            "distinctions": [
                {
                    "note": "pinch = states how much margin remains on each constraint and names the one that binds; operations = names the objective, the constraints that bound "
                    "it, and the tradeoffs among them",
                    "token": "operations",
                },
                {
                    "note": "pinch = which limit decides the outcome, found by remaining distance; lever = which element's change moves the outcome most, found by sensitivity",
                    "token": "lever",
                },
                {
                    "note": "pinch = distance from each limit at the stated demand; boom = what changes between a named low and a named high value of scale",
                    "token": "boom",
                },
                {
                    "note": "pinch = ranks the constraints that remain by margin; release = removes constraints that would dissolve if the current state changed",
                    "token": "release",
                },
            ],
            "heuristics": [
                "how close are we to the limit",
                "which constraint binds first",
                "what runs out first",
                "where is the tightest spot",
                "how much room is left",
                "what is the real limit",
                "headroom and bottleneck",
                "weakest link",
            ],
        },
        "polar": {
            "distinctions": [
                {
                    "note": "polar = what behavior is drawn toward or pushed away from by incentive; operations = the objective, its constraints, and the tradeoffs among them",
                    "token": "operations",
                },
                {
                    "note": "polar = what behavior is drawn toward or pushed away from by reward and penalty; stable = which states maintain themselves after a disturbance",
                    "token": "stable",
                },
                {
                    "note": "balance = forces offsetting each other; polar = attraction toward some states and aversion from others",
                    "token": "balance",
                },
            ],
            "heuristics": [
                "what attracts and repels",
                "pull toward and push away from",
                "what are the incentives and disincentives",
                "goals and anti-goals",
                "what pulls toward and pushes away",
                "what's the attractor and repeller",
                "positive and negative forces",
                "what are the attractors and repellers in this system's design space",
            ],
        },
        "preserve": {
            "distinctions": [
                {
                    "note": "preserve = constrain changes to keep existing components working unchanged; absorb = check whether a repeat of the same step adds anything",
                    "token": "absorb",
                },
                {
                    "note": "migrate = introduce a transition path toward a new structure; preserve = constrain changes to keep existing components working unchanged",
                    "token": "migrate",
                },
                {
                    "note": "reset = discard compatibility constraints; preserve = explicitly maintain them",
                    "token": "reset",
                },
                {
                    "note": "preserve = maintain compatibility with existing structures; grain = identify which directions are already structurally determined before choosing",
                    "token": "grain",
                },
                {
                    "note": "preserve = maintain compatibility with existing structures; yield = allow natural resolution with minimal guidance",
                    "token": "yield",
                },
            ],
            "heuristics": [
                "don't break existing behavior",
                "maintain backward compatibility",
                "keep existing interfaces working",
                "non-breaking change",
                "preserve the contract",
                "existing clients must still work",
                "no breaking changes",
                "stay compatible with",
            ],
        },
        "presume": {
            "distinctions": [
                {
                    "note": "presume = act on a stated assumption and revise on contrary evidence; guard = reject on violation",
                    "token": "guard",
                },
                {
                    "note": "yield = take the minimal intervention and let the system's own dynamics resolve the rest; presume = commit to one option now and revise it when "
                    "evidence contradicts it",
                    "token": "yield",
                },
                {
                    "note": "robust = reason under uncertainty by naming where each option fails and an alternative succeeds; presume = commit to one plausible option and "
                    "revise when a stated observation contradicts it",
                    "token": "robust",
                },
                {
                    "note": "control = confine recommendations to factors within agency; presume = proceed on open choices without waiting for approval, deferring only what "
                    "cannot be undone",
                    "token": "control",
                },
                {
                    "note": "presume = decide an open choice now without waiting for approval and revise it on contrary evidence; lazy = decide a choice only at the step that "
                    "first needs it and record the rest as pending",
                    "token": "lazy",
                },
                {
                    "note": "presume = acts on a plausible option without asking and revises on contrary evidence; pilot = ranks steps and options by how fast they resolve "
                    "uncertainty",
                    "token": "pilot",
                },
            ],
            "heuristics": [
                "make a call and move on",
                "don't ask permission",
                "guess and adjust",
                "decide now, revise later",
                "bias toward action",
                "assume and proceed",
                "don't block on approval",
                "act and correct course if wrong",
            ],
        },
        "prioritize": {
            "distinctions": [
                {
                    "note": "order = abstract structural reasoning about ordering schemes; prioritize = rank by importance or impact with explicit rationale",
                    "token": "order",
                },
                {
                    "note": "prioritize = ranks by a criterion the response chooses and names; pilot = ranks by one fixed criterion, learning rate, with named unknowns",
                    "token": "pilot",
                },
            ],
            "heuristics": [
                "prioritize",
                "what should we do first",
                "rank by impact",
                "most important first",
                "order by priority",
                "what matters most",
                "high-priority items",
                "rank and explain the ranking",
                "what would you change first",
                "rank recommendations by effect on the whole",
                "highest-leverage fixes",
            ],
        },
        "prism": {
            "distinctions": [
                {
                    "note": "analog = apply one structural mapping from a known case; prism = enumerate N named frames first, then apply each independently",
                    "token": "analog",
                },
                {
                    "note": "sweep = enumerate options without applying any; prism = enumerate frames and apply each, producing a result per frame",
                    "token": "sweep",
                },
                {
                    "note": "spur = fork on a key assumption and pursue each branch; prism = enumerate named cognitive frames as a precondition, then apply each",
                    "token": "spur",
                },
                {
                    "note": "orbit = vary initial conditions to find invariant attractor geometry; prism = apply intentionally chosen named frames to surface what each "
                    "independently reveals",
                    "token": "orbit",
                },
                {
                    "note": "prism = enumerate complementary vantage frames and keep all N; eliminate = enumerate competing rivals and collapse toward the survivors",
                    "token": "eliminate",
                },
                {
                    "note": "prism = enumerate N cognitive frames and apply each in parallel; shoshin = sort the frames in play into admit/exclude/default and reason under one "
                    "selection guarded by a leak check. prism multiplies lenses and keeps them all; shoshin removes and imports frames deliberately and audits reuse of "
                    "excluded ones.",
                    "token": "shoshin",
                },
            ],
            "heuristics": [
                "look at this from multiple angles",
                "apply different lenses",
                "consider multiple perspectives",
                "what does this look like from each vantage point",
                "enumerate the frames and apply each",
                "think about this as a regulator, then as a user, then as an engineer",
                "force structurally different restatements",
                "what would each stakeholder see",
                "apply N independent viewpoints",
                "brainstorm from multiple lenses",
                "brainstorm from each stakeholder perspective",
                "ideate across different viewpoints",
                "generate ideas from each angle",
            ],
        },
        "probability": {
            "distinctions": [
                {
                    "note": "probability = what can be inferred about an underlying value despite noise; pulse = where signal degrades or gets lost in transmission and what "
                    "detects it",
                    "token": "pulse",
                },
                {
                    "note": "calc = general quantitative computation; probability = specifically statistical and probabilistic reasoning under uncertainty",
                    "token": "calc",
                },
            ],
            "heuristics": [
                "how likely is",
                "what's the probability",
                "expected value",
                "confidence interval",
                "statistical significance",
                "base rate",
                "probability of failure",
                "how certain are we",
                "Bayesian reasoning",
                "likelihood",
                "how likely is this race condition to occur in the production system",
                "estimate the probability of this edge case occurring",
                "estimate the underlying value from noisy data",
                "separate signal from noise in measurements",
            ],
        },
        "prune": {
            "distinctions": [
                {
                    "note": "prune = presume each element of the subject removable and keep the smallest set that still serves its stated purpose; minimal = the smallest answer "
                    "that satisfies the request",
                    "token": "minimal",
                },
                {
                    "note": "prune = remove elements that perform no function toward a stated purpose or duplicate one a retained element performs; collapse = unify equivalent "
                    "representations so that nothing asserted before is lost",
                    "token": "collapse",
                },
                {
                    "note": "prune = presume each existing element removable and require it to name a function no other retained element performs; winnow = choose among candidate "
                    "work by value over cost, with taking no action always a candidate",
                    "token": "winnow",
                },
                {
                    "note": "prune = test each existing element of a subject against a stated purpose, presuming it removable; converge = narrow a set of options toward a "
                    "recommendation, naming each option not carried forward",
                    "token": "converge",
                },
            ],
            "heuristics": [
                "what can I cut",
                "what can be removed",
                "strip this down to essentials",
                "smallest version that still works",
                "is anything here unnecessary",
                "is this overbuilt",
                "what earns its place",
                "what is dead weight",
                "minimalist version",
                "remove everything that does not serve the goal",
            ],
        },
        "pulse": {
            "distinctions": [
                {
                    "note": "pulse (method) = analyses a transfer as a channel; lag (scope) = attends to the return path from an action to the actor",
                    "token": "lag",
                },
                {
                    "note": "pulse = where signal degrades or gets lost in transmission and what detects it; probability = what can be inferred about an underlying value despite "
                    "noise",
                    "token": "probability",
                },
                {
                    "note": "flow = narrate step-by-step sequence; pulse = model how the medium changes what arrives — noise, distortion, reach, timing, persistence, and "
                    "attention cost",
                    "token": "flow",
                },
            ],
            "heuristics": [
                "where does signal get lost",
                "where does data degrade",
                "signal fidelity",
                "where is information lost in transmission",
                "where does the message get distorted",
                "trace signal path through the system",
                "where does noise enter",
                "signal-to-noise",
                "observability pipeline fidelity",
                "where does signal get lost in this event pipeline",
                "where does data degrade as it passes through these service boundaries",
                "how does this notification reach people",
                "synchronous versus asynchronous communication",
                "push versus pull delivery",
                "how does the alert compete for attention",
                "interruption cost of notifications",
                "who receives this broadcast and when",
                "real-time video versus a recorded message",
                "which channel should this announcement go through",
            ],
        },
        "rebase": {
            "distinctions": [
                {
                    "note": "rebase (method) = re-expresses every item under one new basis; swap (scope) = attends to which exchanges of parts make no difference",
                    "token": "swap",
                },
                {
                    "note": "crystal = prescriptively restructures the artifact; rebase = descriptively re-expresses existing items under a new frame without altering them",
                    "token": "crystal",
                },
                {
                    "note": "dimension = discovers implicit axes of analysis; rebase = applies a named alternative basis to re-express existing items",
                    "token": "dimension",
                },
                {
                    "note": "shift = rotates through distinct perspectives contrasting how each interprets the same facts; rebase = re-expresses every item under one singular "
                    "new basis",
                    "token": "shift",
                },
                {
                    "note": "reify = makes implicit patterns explicit as formal rules; rebase = re-expresses already-explicit items under a different organizing frame",
                    "token": "reify",
                },
                {
                    "note": "cluster = groups items by shared characteristics without naming a new basis or required visibility gain; rebase = requires naming original basis, "
                    "new basis, and what became visible",
                    "token": "cluster",
                },
            ],
            "heuristics": [
                "re-express this under a different basis",
                "what if I organized this by X instead",
                "reframe these items",
                "same items, different coordinate system",
                "change the organizing principle",
                "what structure becomes visible if I group by",
                "transform the basis",
                "reclassify these under a different axis",
                "show me what this looks like organized by priority instead of sequence",
                "re-express this feedback organized by who owns the fix",
            ],
        },
        "redact": {
            "distinctions": [
                {
                    "note": "pull = extract a subset to keep; redact = rewrite the whole with named categories omitted",
                    "token": "pull",
                },
                {
                    "note": "narrow = restrict scope of discussion; redact = full scope preserved, named sensitive categories removed from content",
                    "token": "narrow",
                },
                {
                    "note": "fix = reformat existing content preserving meaning; redact = rewrite changing content by removing named categories",
                    "token": "fix",
                },
                {
                    "note": "dam (scope) = define containment boundaries conceptually; redact = actively apply removal criteria to produce clean output",
                    "token": "dam",
                },
                {
                    "note": "redact = the output excludes the named categories of content; own = every recommended action affects only artifacts private to the operator",
                    "token": "own",
                },
            ],
            "heuristics": [
                "rewrite for general audience",
                "sanitize for public sharing",
                "remove internal information",
                "clean this up for external use",
                "what can I share externally",
                "remove confidential details",
                "prepare for external publication",
                "anonymize this",
                "make this safe to share",
                "strip sensitive details",
            ],
        },
        "reify": {
            "distinctions": [
                {
                    "note": "analysis = describe and structure; reify = convert implicit patterns into explicit formal rules",
                    "token": "analysis",
                },
                {
                    "note": "reify = surface one implicit pattern as an explicit rule; crystal = systemic shift toward structural explicitness",
                    "token": "crystal",
                },
                {
                    "note": "reify = makes implicit patterns explicit as formal rules; rebase = re-expresses already-explicit items under a different organizing frame",
                    "token": "rebase",
                },
            ],
            "heuristics": [
                "name this pattern",
                "what principle is this following",
                "give this a name",
                "I've found a pattern everyone follows implicitly — encode it as an explicit rule",
                "what rules actually govern this",
                "what constraints should be formally stated",
                "make this convention into a constraint",
            ],
        },
        "release": {
            "distinctions": [
                {
                    "note": "release = removes constraints that would dissolve if the current state changed; pinch = ranks the constraints that remain by margin",
                    "token": "pinch",
                },
                {
                    "note": "shift = rotate through multiple cognitive perspectives; release = reduce distortion by loosening identification with transient states or roles "
                    "rather than rotating perspective",
                    "token": "shift",
                },
                {
                    "note": "release = loosen attachment to an outcome; sense = surface the weighted impression before it is analytically unpacked",
                    "token": "sense",
                },
            ],
            "heuristics": [
                "let go of the outcome",
                "detach from the result",
                "stop over-identifying with the role",
                "reduce attachment",
                "clarity through non-attachment",
                "separate the outcome from the person",
                "non-attached analysis",
                "release the assumption",
                "stop holding onto X",
            ],
        },
        "reset": {
            "distinctions": [
                {
                    "note": "preserve = maintain existing compatibility; reset = discard it entirely",
                    "token": "preserve",
                },
                {
                    "note": "migrate = change while keeping temporary compatibility; reset = break from prior commitments without a transition path",
                    "token": "migrate",
                },
            ],
            "heuristics": [
                "start fresh",
                "ignore existing constraints",
                "greenfield design",
                "rebuild from scratch",
                "no legacy assumptions",
                "pretend it doesn't exist yet",
                "clean slate",
                "break from the current design",
            ],
        },
        "rigor": {
            "distinctions": [
                {
                    "note": "verify = apply falsification pressure to claims; rigor = discipline the reasoning process throughout",
                    "token": "verify",
                },
                {
                    "note": "rigor = disciplined, well-justified reasoning throughout; atomic = specifically controls step granularity — one observable change per step. Rigorous "
                    "reasoning can still bundle multiple changes.",
                    "token": "atomic",
                },
                {
                    "note": "rigor = disciplined logical reasoning; objectivity = separate what is factual from what is evaluative",
                    "token": "objectivity",
                },
            ],
            "heuristics": [
                "be rigorous",
                "make the reasoning explicit",
                "disciplined analysis",
                "careful reasoning",
                "justify each step",
                "logical rigor",
                "no handwaving",
                "substantiate your claims",
                "make the reasoning behind this algorithm explicit",
                "apply rigorous analysis to this performance claim",
            ],
        },
        "ritual": {
            "distinctions": [
                {
                    "note": "ritual = structured by established roles and procedures; melody = coordination through timing and synchronization",
                    "token": "melody",
                }
            ],
            "heuristics": [
                "follow established procedures",
                "respect the roles",
                "maintain social order",
                "proper conduct",
                "ritualized process",
                "according to tradition",
                "roles and responsibilities",
            ],
        },
        "robust": {
            "distinctions": [
                {
                    "note": "robust = select options that perform across uncertain futures; absorb = reason as if each step may be repeated and favor forms where the first "
                    "performance suffices",
                    "token": "absorb",
                },
                {
                    "note": "survive = behavior when exposed to live uncontrolled conditions; robust = select options that perform across uncertain futures",
                    "token": "survive",
                },
                {
                    "note": "robust = reason under uncertainty by naming where each option fails and an alternative succeeds; presume = commit to one plausible option and revise "
                    "when a stated observation contradicts it",
                    "token": "presume",
                },
                {
                    "note": "robust = select options that survive across uncertain futures; grain = find which options are already foreclosed by the system's dominant modes",
                    "token": "grain",
                },
            ],
            "heuristics": [
                "robust to uncertainty",
                "works across scenarios",
                "hedge against uncertainty",
                "perform across many futures",
                "uncertainty-aware decision",
                "which option survives the most scenarios",
                "resilient to unknowns",
                "option value under uncertainty",
                "does this function handle all edge cases in the input type",
                "is this implementation robust to unexpected state",
            ],
        },
        "root": {
            "distinctions": [
                {
                    "note": "depends = trace what relies on what; root = reduce multiple representations to a single authoritative locus",
                    "token": "depends",
                },
                {
                    "note": "mapping = surface elements and relationships; root = identify or enforce the single canonical source among them",
                    "token": "mapping",
                },
            ],
            "heuristics": [
                "where is the single source of truth",
                "we have duplicate definitions",
                "which config is authoritative",
                "DRY violation",
                "multiple representations of the same thing",
                "who owns this data",
                "derive X from Y instead of duplicating",
                "canonical source for",
                "reduce duplication to derivation",
                "where is the single source of truth for this data",
                "we have duplicate definitions of this concept — find the canonical one",
            ],
        },
        "seep": {
            "distinctions": [
                {
                    "note": "seep = find influence that extends past the boundary the system states; knit = judge whether what is inside a boundary belongs together",
                    "token": "knit",
                },
                {
                    "note": "bound = introduce or reinforce propagation limits proactively; seep = identify where those limits have been violated or never existed",
                    "token": "bound",
                },
                {
                    "note": "cross (scope) = concerns spanning modules by design; seep (method) = concerns overreaching their intended scope unintentionally",
                    "token": "cross",
                },
                {
                    "note": "snag = surface where coupling seams exist; seep = identify where influence from those seams has leaked past intended scope",
                    "token": "snag",
                },
                {
                    "note": "shear/sever = install a separation; seep = audit whether the boundary is actually holding after installation",
                    "token": "sever",
                },
                {
                    "note": "seep = identify where that coupling has leaked past intended scope; mesh = describe how coupling propagates across a seam",
                    "token": "mesh",
                },
            ],
            "heuristics": [
                "where does this leak",
                "scope creep",
                "responsibility overreach",
                "bleeding concerns",
                "what crosses boundary lines uninvited",
                "where is influence extending too far",
                "coupling from overreach",
                "what is reaching outside its scope",
                "is the boundary actually holding",
                "did the decoupling work",
                "has coupling re-emerged through a side channel",
            ],
        },
        "sense": {
            "distinctions": [
                {
                    "note": "indirect = form that puts reasoning before the conclusion; sense = method that holds impression before decomposition, without necessarily resolving",
                    "token": "indirect",
                },
                {
                    "note": "shift = rotate through distinct perspectives; sense = hold weighted signals from the current vantage before committing to one",
                    "token": "shift",
                },
                {
                    "note": "release = loosen attachment to an outcome; sense = surface the weighted impression before it is analytically unpacked",
                    "token": "release",
                },
                {
                    "note": "sense = the impression held before criteria are applied; check = the verdict against stated criteria (sense then check when quality is not pass/fail)",
                    "token": "check",
                },
                {
                    "note": "sense = the overall effect of the subject as a whole; norm = classify each departure from established practice as warranted or not",
                    "token": "norm",
                },
                {
                    "note": "sense = the holistic impression held before criteria are applied; good = the criteria a judgment rests on",
                    "token": "good",
                },
            ],
            "heuristics": [
                "what does this feel like",
                "what's your sense of",
                "surface your impression",
                "weighted intuition",
                "felt gradient",
                "hold the uncertainty",
                "pre-reductive judgment",
                "compressed impression",
                "give an expert judgment",
                "honest first reaction",
                "explain why this feels wrong",
                "gut check on quality",
                "first impression of this design",
                "what works and what does not",
            ],
        },
        "sever": {
            "distinctions": [
                {
                    "note": "bound = limit how far effects propagate; sever = introduce a structural separation that routes all interaction through explicit interfaces",
                    "token": "bound",
                },
                {
                    "note": "domains = identify bounded contexts; sever = introduce or reinforce separations between them",
                    "token": "domains",
                },
                {
                    "note": "snag/mesh = diagnose coupling seams; sever = address it by structural separation",
                    "token": "snag",
                },
                {
                    "note": "sever = introduce structural separation; seep = audit whether the boundary is holding after separation",
                    "token": "seep",
                },
                {
                    "note": "sever = restructure to introduce separations broadly; shear = targeted steps to separate or realign specific coupled domains",
                    "token": "shear",
                },
            ],
            "heuristics": [
                "enforce domain separation",
                "make these modules independent",
                "controlled interfaces only",
                "route interactions through explicit interfaces",
                "make direct dependency structurally impossible",
                "enforce that all interaction goes through a defined interface",
                "make this separation permanent, not just a plan",
                "this needs to be architectural not just procedural",
            ],
        },
        "shear": {
            "distinctions": [
                {
                    "note": "snag = identify the coupling seams; shear = outline steps to separate them",
                    "token": "snag",
                },
                {
                    "note": "sever = restructure to introduce separations broadly; shear = targeted steps to separate or realign specific coupled domains",
                    "token": "sever",
                },
                {
                    "note": "shear = outline steps to separate coupled domains; mesh = describe the propagation structure before separating",
                    "token": "mesh",
                },
            ],
            "heuristics": [
                "how to separate these",
                "steps to decouple",
                "realign these domains",
                "outline the separation",
                "how to untangle",
                "give me a plan to pull these apart",
                "what are the steps to separate these two things",
                "give me a migration plan to decouple these",
                "step-by-step refactor to separate these modules",
                "how do I extract this code into its own service",
            ],
        },
        "shift": {
            "distinctions": [
                {
                    "note": "models = apply named mental models; shift = rotate through distinct cognitive modes or stakeholder perspectives",
                    "token": "models",
                },
                {
                    "note": "shift = rotates through distinct perspectives contrasting how each interprets the same facts; rebase = re-expresses every item under one singular new "
                    "basis",
                    "token": "rebase",
                },
                {
                    "note": "shift = rotate through multiple cognitive perspectives; release = reduce distortion by loosening identification with transient states or roles rather "
                    "than rotating perspective",
                    "token": "release",
                },
                {
                    "note": "shift = rotate through distinct perspectives; sense = hold weighted signals from the current vantage before committing to one",
                    "token": "sense",
                },
                {
                    "note": "shift = rotate through perspectives; square = derive the full relational structure of a binary opposition as a semantic map",
                    "token": "square",
                },
                {
                    "note": "shift = rotate through lenses on the same fixed facts and context; shoshin = exclude some frames so the pass genuinely cannot reason under them and "
                    "admit others deliberately, then report the divergence as a finding. shift re-views everything; a shoshin pass deliberately reasons under a selected "
                    "subset.",
                    "token": "shoshin",
                },
            ],
            "heuristics": [
                "look at this from multiple angles",
                "different perspectives",
                "rotate through lenses",
                "six thinking hats",
                "shift perspectives",
                "what would X think about this",
                "see it through different frames",
                "consider multiple viewpoints",
                "look at this architecture from the perspective of the on-call engineer",
                "rotate through the developer, operator, and user perspectives on this design",
            ],
        },
        "shoshin": {
            "distinctions": [
                {
                    "note": "lateral = resist the first framing of the problem; shoshin = sort the frames in play into admit/exclude/default for a pass, reason under that "
                    "selection, then run a leak check and reconcile the divergence. lateral changes the entry angle; shoshin changes which frames are admissible and "
                    "audits leakage.",
                    "token": "lateral",
                },
                {
                    "note": "shift = rotate through lenses on the same fixed facts and context; shoshin = exclude some frames so the pass genuinely cannot reason under them and "
                    "admit others deliberately, then report the divergence as a finding. shift re-views everything; a shoshin pass deliberately reasons under a selected "
                    "subset.",
                    "token": "shift",
                },
                {
                    "note": "prism = enumerate N cognitive frames and apply each in parallel; shoshin = sort the frames in play into admit/exclude/default and reason under one "
                    "selection guarded by a leak check. prism multiplies lenses and keeps them all; shoshin removes and imports frames deliberately and audits reuse of "
                    "excluded ones.",
                    "token": "prism",
                },
            ],
            "heuristics": [
                "beginner's mind",
                "reason with fresh eyes",
                "set aside our assumptions",
                "what would someone new to this conclude",
                "outsider perspective",
                "reason through these specific frames",
                "exclude our inherited framing and admit a fresh one",
                "check whether our accumulated framing is load-bearing here",
                "partition my reasoning by which frames govern",
                "reason about different parts under different frames",
                "dynamically choose which frames apply to this pass",
            ],
        },
        "simulation": {
            "distinctions": [
                {
                    "note": "sim = standalone scenario narrative of what unfolds; simulation method = enriches probe/plan with thought-experiment reasoning about feedback "
                    "loops, tipping points, and emergent system behaviour",
                    "token": "sim",
                },
                {
                    "note": "boom = scale extremes; simulation = systemic feedback dynamics",
                    "token": "boom",
                },
                {
                    "note": "simulation = project one scenario forward over time; orbit = vary starting conditions across many trajectories to find invariant attractor "
                    "geometry",
                    "token": "orbit",
                },
            ],
            "heuristics": [
                "run a thought experiment",
                "trace feedback loops",
                "where would bottlenecks emerge",
                "tipping point analysis",
                "what emergent effects would arise",
                "project systemic dynamics",
                "model how effects compound over time",
                "trace through this code path manually to verify the logic",
                "run a thought experiment on what happens when this cache expires",
            ],
        },
        "snag": {
            "distinctions": [
                {
                    "note": "snag = surfacing the coupled domains and seams where responsibilities are intermixed; guard = the policy for a violation at a seam, reject at the "
                    "boundary",
                    "token": "guard",
                },
                {
                    "note": "mesh = describe how coupling propagates; snag = surface where the coupling seams are",
                    "token": "mesh",
                },
                {
                    "note": "shear = outline separation steps; snag = identify the coupling seams that need separating",
                    "token": "shear",
                },
                {
                    "note": "snag = surface where the coupling seams are (where is it broken?); seep = audit whether influence has leaked past intended scope (did it work?)",
                    "token": "seep",
                },
                {
                    "note": "snag = surface where coupling seams exist; melody = rate the quality of a seam across three pressure dimensions",
                    "token": "melody",
                },
                {
                    "note": "snag (method) = analytical lens for finding or resolving coupling; coupling (form) = output structured as a coupling map",
                    "token": "coupling",
                },
                {
                    "note": "snag = diagnose coupling seams; sever = address coupling by structural separation",
                    "token": "sever",
                },
            ],
            "heuristics": [
                "where are these coupled",
                "find the coupling seams",
                "identify coupling",
                "where is ownership unclear",
                "where are responsibilities intermixed",
                "surface the seams",
                "what can't be cleanly separated",
            ],
        },
        "split": {
            "distinctions": [
                {
                    "note": "dimension = surface analytical axes; split = decompose into component parts for provisional isolated analysis",
                    "token": "dimension",
                }
            ],
            "heuristics": [
                "break this into parts",
                "decompose",
                "analyze each component separately",
                "isolate the pieces",
                "divide and analyze",
                "separate concerns",
                "split into sub-problems",
                "analyze in isolation",
            ],
        },
        "spur": {
            "distinctions": [
                {
                    "note": "sweep = enumerate option space without forking; spur = fork on a key assumption and pursue each path before evaluating",
                    "token": "sweep",
                },
                {
                    "note": "spur (method) = branch on key assumptions and prune; fourfold = apply tetralemma exhaustion across all four logical positions",
                    "token": "fourfold",
                },
                {
                    "note": "spur = branch on key assumptions in parallel; lateral = resist the first framing before branching",
                    "token": "lateral",
                },
                {
                    "note": "spur = fork on a key assumption and pursue each branch; prism = enumerate named cognitive frames as a precondition, then apply each",
                    "token": "prism",
                },
            ],
            "heuristics": [
                "explore multiple paths",
                "consider different approaches in parallel",
                "branch the reasoning",
                "multiple lines of reasoning",
                "explore alternatives before choosing",
                "parallel hypotheses",
                "explore multiple approaches to this refactor in parallel",
                "generate three different implementations and compare them",
            ],
        },
        "square": {
            "distinctions": [
                {
                    "note": "fourfold = exhaust logical stance space (true/false/both/neither); square = map semantic opposition field (A, not-A, contrary-A, contrary-not-A) to "
                    "surface hidden concepts",
                    "token": "fourfold",
                },
                {
                    "note": "shift = rotate through perspectives; square = derive the full relational structure of a binary opposition as a semantic map",
                    "token": "shift",
                },
            ],
            "heuristics": [
                "semiotic square",
                "Greimas square",
                "what's the opposite of the opposite",
                "map the semantic field",
                "what concepts are hidden in this binary",
                "what does the negation of each term reveal",
                "what's suppressed by framing it as A vs B",
                "semantic opposition",
                "contrariety and contradiction",
                "what four positions does this opposition generate",
            ],
        },
        "stumble": {
            "distinctions": [
                {
                    "note": "stumble = model a reader's existing understanding and name where the subject contradicts it; gap = find assumptions the subject treats as explicit "
                    "but leaves implicit, whoever reads it",
                    "token": "gap",
                },
                {
                    "note": "stumble = failures of understanding in a named reader, each traced to the assumption that produces it; adversarial = failures of the subject "
                    "itself, found by category",
                    "token": "adversarial",
                },
                {
                    "note": "stumble = a reader's expectation set against the subject, including expectations no established practice supports; norm = the subject set against "
                    "established practice, whether or not any reader expected it",
                    "token": "norm",
                },
                {
                    "note": "stumble = enumerate the ways a reader could go wrong across the subject, with a confidence tier for each; diagnose = narrow to the cause of one "
                    "observed symptom (use a reported confusion as that symptom when the cause is wanted)",
                    "token": "diagnose",
                },
                {
                    "note": "stumble = what a named reader would take the subject to mean; unknowns = what has not been considered or named, regardless of who is reading",
                    "token": "unknowns",
                },
            ],
            "heuristics": [
                "where will the reader get confused",
                "why was this confusing",
                "why did I misread this",
                "what will someone misunderstand",
                "what would a newcomer assume",
                "predict confusion",
                "where does this contradict what they expect",
                "what will a first-time user get wrong",
                "hidden assumptions a reader brings",
                "misleading names or labels",
                "anticipate misunderstanding",
                "explain my confusion at first glance",
                "what does the user expect here",
            ],
        },
        "survive": {
            "distinctions": [
                {
                    "note": "survive = durability, claims stay provisional until exposed to live conditions; pin = provenance, each claim about the subject traced to a recorded "
                    "observation",
                    "token": "pin",
                },
                {
                    "note": "verify = design a challenge against a claim analytically; survive = let uncontrolled environmental exposure answer whether the claim held",
                    "token": "verify",
                },
                {
                    "note": "ground = staged external derivation that earns permission to exist; survive = post-derivation environmental exposure that determines whether what "
                    "was built remains valid",
                    "token": "ground",
                },
                {
                    "note": "experimental = propose a test to challenge a claim; survive = what the uncontrolled environment actually returned",
                    "token": "experimental",
                },
                {
                    "note": "survive = behavior when exposed to live uncontrolled conditions; balance = how opposing forces produce equilibrium or instability",
                    "token": "balance",
                },
                {
                    "note": "survive = behavior when exposed to live uncontrolled conditions; boom = behavior at extremes of scale/intensity where things qualitatively break or "
                    "dominate",
                    "token": "boom",
                },
                {
                    "note": "survive = behavior when exposed to live uncontrolled conditions; robust = select options that perform across uncertain futures",
                    "token": "robust",
                },
            ],
            "heuristics": [
                "what survived in production",
                "does this hold under real conditions",
                "production behavior vs design intent",
                "what remained valid after deployment",
                "telemetry vs specification",
                "what happened when real users encountered it",
                "live environment as authority",
                "what did the world keep",
                "does this code survive real production traffic patterns",
                "what happened when we deployed this to staging — did it hold",
            ],
        },
        "sweep": {
            "distinctions": [
                {
                    "note": "spur = fork on a key assumption and pursue paths; sweep = broad enumeration without forking on a specific choice",
                    "token": "spur",
                },
                {
                    "note": "sweep (method) = generate options broadly without commitment; fourfold = exhaust logical stance space (A / not-A / both / neither) before closure",
                    "token": "fourfold",
                },
                {
                    "note": "sweep = enumerate options without applying any; prism = enumerate frames and apply each, producing a result per frame",
                    "token": "prism",
                },
            ],
            "heuristics": [
                "what are the options",
                "explore the solution space",
                "what approaches exist",
                "brainstorm possibilities",
                "what could we do",
                "survey the landscape",
                "open-ended exploration",
                "what's possible here",
                "what are all the possible approaches to this architecture problem",
                "explore the solution space before committing to this design",
            ],
        },
        "systemic": {
            "distinctions": [
                {
                    "note": "systemic = interacting whole with components, boundaries, flows and feedback; loop = signed causal links among variables with each closed cycle "
                    "labeled reinforcing or balancing",
                    "token": "loop",
                },
                {
                    "note": "analysis = describe and structure; systemic = reason about interactions and emergence",
                    "token": "analysis",
                },
                {
                    "note": "systemic = feedback loops and emergent dynamics; afford = structural availability shapes what actors perceive as actionable",
                    "token": "afford",
                },
                {
                    "note": "systemic = interacting whole; grove = rate of accumulation through mechanisms",
                    "token": "grove",
                },
                {
                    "note": "systemic = feedback loops and emergent behavior; operations = OR/management science frameworks for resource and flow optimization",
                    "token": "operations",
                },
                {
                    "note": "systemic = map components, flows, and feedback loops; orbit = identify recurrent structural form that persists across varied trajectories",
                    "token": "orbit",
                },
            ],
            "heuristics": [
                "systems thinking",
                "feedback loops",
                "emergent behavior",
                "system as a whole",
                "how do the parts interact",
                "unintended consequences",
                "second order effects across the system",
                "interconnections",
                "apply systems thinking to this service's failure modes",
                "identify the feedback loops causing this bug to recur",
            ],
        },
        "thrust": {
            "distinctions": [
                {
                    "note": "balance = acceptable equilibrium state between opposing forces; thrust = identify and catalog the competing forces themselves",
                    "token": "balance",
                }
            ],
            "heuristics": [
                "what are the trade-offs",
                "weigh the options",
                "competing forces",
                "design trade-offs",
                "pros and cons of each approach",
                "alternative configurations",
                "what are we trading off",
                "evaluate alternatives across dimensions",
                "what are the trade-offs between these two architectural choices",
                "weigh consistency vs availability for this data store decision",
            ],
        },
        "trace": {
            "distinctions": [
                {
                    "note": "flow = describe linear ordering of stages; trace = narrate the sequential control/data progression with intermediate steps",
                    "token": "flow",
                },
                {
                    "note": "mint = make generative assumptions explicit for derivability; trace = narrate the sequential progression for observability",
                    "token": "mint",
                },
                {
                    "note": "trace = narrate the sequential progression for observability; chain = enforce that each step derives from the previous step's actual content",
                    "token": "chain",
                },
                {
                    "note": "trace = narrate the sequential control/data progression; mark = record checkpoint observations without narrating",
                    "token": "mark",
                },
            ],
            "heuristics": [
                "show your work",
                "make intermediate steps visible",
                "how did we get here",
                "make the process traceable",
                "show each decision",
                "observable execution",
                "audit the steps",
                "I want to follow along",
                "surface intermediate state",
                "show your work deriving this algorithm's complexity",
                "make each transformation step in this data pipeline visible",
            ],
        },
        "unknowns": {
            "distinctions": [
                {
                    "note": "unknowns (method) = what has not yet been considered or named, by category; lacuna (scope) = what the shape of the present elements implies is "
                    "absent",
                    "token": "lacuna",
                },
                {
                    "note": "assume (scope) = restrict analysis to the premises domain; unknowns (method) = surface what has not yet been considered or named",
                    "token": "assume",
                },
                {
                    "note": "unknowns = what has not been considered or named, regardless of who is reading; stumble = what a named reader would take the subject to mean",
                    "token": "stumble",
                },
                {
                    "note": "unknowns = categories of consideration the subject omits, each with an instance found; adversarial = categories of failure the subject can "
                    "exhibit, each with an instance found",
                    "token": "adversarial",
                },
            ],
            "heuristics": [
                "what are we missing",
                "what don't we know that we don't know",
                "unknown unknowns",
                "what questions haven't we asked",
                "critical blind spots",
                "what's not on our radar",
                "gaps in our knowledge",
                "what could surprise us",
                "what don't we know about this codebase's behavior under load",
                "identify the unknown unknowns before starting this refactor",
            ],
        },
        "verify": {
            "distinctions": [
                {
                    "note": "gate blocks action until a condition is met; falsify requires assertion-bound failing and passing observations; verify applies falsification "
                    "pressure to claims without requiring an observation pair.",
                    "token": "gate",
                },
                {
                    "note": "rigor = disciplined reasoning process; verify = apply explicit falsification to the outputs",
                    "token": "rigor",
                },
                {
                    "note": "ground = derive an enforcement process before acting; verify = apply falsification pressure to claims. verify is one thing ground might derive.",
                    "token": "ground",
                },
                {
                    "note": "verify = falsify specific claims; bias = identify cognitive mechanisms producing distortion",
                    "token": "bias",
                },
                {
                    "note": "verify = apply falsification pressure internally; cite = anchor claims to external sources the user can check",
                    "token": "cite",
                },
                {
                    "note": "verify = specify one claim's falsification conditions; eliminate = operate over a set, striking each member with a typed defeater and reporting "
                    "survivors",
                    "token": "eliminate",
                },
                {
                    "note": "verify = apply falsification pressure analytically; experimental = propose actual runnable tests",
                    "token": "experimental",
                },
                {
                    "note": "verify = design a challenge against a claim analytically; survive = let uncontrolled environmental exposure answer whether the claim held",
                    "token": "survive",
                },
                {
                    "note": "verify = applies falsification pressure to claims; falsify = requires assertion-bound, mechanically observed failing and passing results with "
                    "retained provenance",
                    "token": "falsify",
                },
            ],
            "heuristics": [
                "verify this",
                "check your reasoning",
                "apply falsification",
                "is this actually true",
                "challenge the claims",
                "what would falsify this",
                "pressure-test the conclusions",
                "don't just assert — verify",
                "what evidence would disprove this",
            ],
        },
        "visual": {
            "distinctions": [
                {
                    "note": "visual = reasoning by placing concepts in named positions that encode relationships; percept = how the subject presents to a perceiver and what "
                    "draws attention",
                    "token": "percept",
                },
                {
                    "note": "draw (channel) = deliver the output as ASCII spatial layout; visual (method) = frame ideas spatially regardless of output format",
                    "token": "draw",
                },
                {
                    "note": "diagram (channel) = Mermaid/D2 code as output; visual (method) = spatial framing of ideas that can be expressed in any output format including prose "
                    "— visual is about topology of thought, diagram is about rendering format",
                    "token": "diagram",
                },
                {
                    "note": "analog (method) = reason through a structural mapping from a specific known case; visual (method) = frame ideas in spatial/positional terms without "
                    "requiring a parallel case",
                    "token": "analog",
                },
                {
                    "note": "visual (method) = spatial framing of ideas regardless of output format; chart (form) = data artifact with spatial encoding",
                    "token": "chart",
                },
                {
                    "note": "visual = render the structure spatially; navigate = orient from the user's current position within the structure and surface available moves",
                    "token": "navigate",
                },
            ],
            "heuristics": [
                "think spatially",
                "spatial framing",
                "place these concepts in space",
                "frame this as a coordinate space",
                "conceptual layout",
                "big-picture structure",
                "map this out conceptually",
                "visual mental model",
                "frame this as a landscape",
                "think spatially about this module's dependency structure",
                "draw the mental map of how these components relate",
                "show me the architecture",
                "map the data flow",
                "trace the sequence",
                "show component relationships",
                "diagram the dependencies",
                "lay out the state machine",
                "where does X sit relative to Y",
            ],
        },
        "winnow": {
            "distinctions": [
                {
                    "note": "winnow = resize candidates for a decision and choose among them by value over cost; earn = audit a finished subject's differences from a reference "
                    "by whether the reference can serve the purpose",
                    "token": "earn",
                },
                {
                    "note": "pick = select among fixed given candidates; winnow = resize each candidate first, then select by a named value-over-cost score (may select 'no "
                    "action')",
                    "token": "pick",
                },
                {
                    "note": "collapse = minimize the response's form; winnow = minimize the candidate work under decision before comparing",
                    "token": "collapse",
                },
                {
                    "note": "atomic = one observable change per execution step; winnow = a selection-time gate on which whole candidate to pursue",
                    "token": "atomic",
                },
                {
                    "note": "winnow = resizes candidates and keeps the best decision-value per cost; pilot = orders by uncertainty resolved per unit of time",
                    "token": "pilot",
                },
                {
                    "note": "winnow = choose among candidate work by value over cost, with taking no action always a candidate; prune = presume each existing element removable "
                    "and require it to name a function no other retained element performs",
                    "token": "prune",
                },
            ],
            "heuristics": [
                "is this worth doing",
                "resize before deciding",
                "smallest version that still changes the decision",
                "is more evidence worth gathering",
                "compare value against total cost",
                "avoid over-investing",
                "keep the best, drop the rest",
            ],
        },
        "yield": {
            "distinctions": [
                {
                    "note": "yield = allow natural resolution with minimal guidance; preserve = maintain compatibility with existing structures",
                    "token": "preserve",
                },
                {
                    "note": "yield = take the minimal intervention and let the system's own dynamics resolve the rest; presume = commit to one option now and revise it when "
                    "evidence contradicts it",
                    "token": "presume",
                },
                {
                    "note": "yield = allow natural resolution with minimal intervention; grain = actively diagnose the latent structural direction before acting",
                    "token": "grain",
                },
            ],
            "heuristics": [
                "let it resolve naturally",
                "minimal intervention",
                "allow organic resolution",
                "wu wei",
                "don't force it",
                "step back and let it unfold",
                "guide without imposing",
            ],
        },
    },
    "scope": {
        "act": {
            "distinctions": [
                {
                    "note": "act = what entities are doing or performing; thing = what entities exist",
                    "token": "thing",
                },
                {
                    "note": "act = the activity currently being performed; jobs = the outcome sought, which persists even if every current activity were removed",
                    "token": "jobs",
                },
                {
                    "note": "act = what is being done or intended; mean = how something is conceptually framed or understood",
                    "token": "mean",
                },
                {
                    "note": "act = what is being done or intended; good = the criteria by which the subject is judged",
                    "token": "good",
                },
                {
                    "note": "act = what is being done or intended; struct = how parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "act = what is being done or intended; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
                {
                    "note": "act = what is being done or intended; time = when things occur and how they change",
                    "token": "time",
                },
                {
                    "note": "act = what is actually being done or intended; afford = the actions a structure makes available, salient, or suppressed",
                    "token": "afford",
                },
            ],
            "heuristics": [
                "what actions",
                "what operations are involved",
                "what tasks are performed",
                "what does it actually do",
                "what work is happening",
                "what are the intended operations",
                "the activities it performs",
                "how is this done today",
                "what is the current workflow",
                "what is being done now",
                "what workarounds are in use",
            ],
        },
        "afford": {
            "distinctions": [
                {
                    "note": "afford = which actions the configuration makes available and salient; percept = what the arrangement makes noticeable and how it directs attention",
                    "token": "percept",
                },
                {
                    "note": "afford = the actions a structure makes available, salient, or suppressed; act = what is actually being done or intended",
                    "token": "act",
                },
                {
                    "note": "afford = which actions the configuration makes available and salient; authority = which actors hold the capacity to choose among them",
                    "token": "authority",
                },
                {
                    "note": "afford = the set of actions open under the structure; lever = the points where applied force shifts the system's equilibrium",
                    "token": "lever",
                },
                {
                    "note": "afford = what the arrangement lets be done; struct = how the parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "afford = how available-action structure pre-shapes individual choices; field = actors interact via a shared medium",
                    "token": "field",
                },
                {
                    "note": "afford = structural availability shapes what actors perceive as actionable; systemic = feedback loops and emergent dynamics",
                    "token": "systemic",
                },
            ],
            "heuristics": [
                "what can be done here",
                "what options are available",
                "what does the design make easy or hard",
                "which actions are hidden or discouraged",
                "why do people take this path",
                "what is the default path",
                "what choices does the setup nudge toward",
                "why do users do X",
                "the design encourages Y",
                "affordances",
                "what the API makes easy",
                "design defaults bias toward",
                "interface suppresses this action",
            ],
        },
        "assume": {
            "distinctions": [
                {
                    "note": "assume = the premises that must hold for the reasoning to function; edges = what the subject needs to start and leaves behind when it stops",
                    "token": "edges",
                },
                {
                    "note": "assume = premises about the inputs or context that must hold for the reasoning to function; must = conditions the subject itself maintains or is "
                    "bound by",
                    "token": "must",
                },
                {
                    "note": "assume = the premises that must hold for it to function; lacuna = what the present structure implies but does not contain",
                    "token": "lacuna",
                },
                {
                    "note": "assume = the premises that must hold for it to function; mean = how something is conceptually framed or understood",
                    "token": "mean",
                },
                {
                    "note": "assume (scope) = restrict analysis to the premises domain; gap (method) = identify where implicit is treated as explicit",
                    "token": "gap",
                },
                {
                    "note": "assume (scope) = restrict analysis to the premises domain; unknowns (method) = surface what has not yet been considered or named",
                    "token": "unknowns",
                },
            ],
            "heuristics": [
                "what assumptions",
                "what are we assuming",
                "what must be true",
                "what preconditions",
                "hidden assumptions",
                "what are we taking for granted",
            ],
        },
        "authority": {
            "distinctions": [
                {
                    "note": "authority = outcomes explained by identifiable actors choosing among alternatives; cause = what produces what whatever the kind of cause",
                    "token": "cause",
                },
                {
                    "note": "authority = which actors hold the capacity to choose among alternatives; afford = which actions the configuration makes available and salient",
                    "token": "afford",
                },
                {
                    "note": "authority = who has decision-making authority; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
                {
                    "note": "authority = outcomes explained through actors who can choose among alternatives; struct = how parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "authority = outcomes explained through actors who can choose among alternatives; stable = states that persist and reinforce themselves",
                    "token": "stable",
                },
                {
                    "note": "authority (scope) = who has decision authority; actors (method) = enrich the response with actor-centered analysis regardless of scope",
                    "token": "actors",
                },
                {
                    "note": "authority = who has authority to act; lever = structural intervention points in the system",
                    "token": "lever",
                },
                {
                    "note": "authority (scope) = identify who has decision-making authority in a system; control (method) = direct evaluation exclusively toward factors within "
                    "agency, excluding those outside it",
                    "token": "control",
                },
            ],
            "heuristics": [
                "who decides",
                "who has authority",
                "who can approve",
                "decision-making",
                "agency",
                "who is responsible",
            ],
        },
        "cause": {
            "distinctions": [
                {
                    "note": "cause = what produces what; lag = when the produced effect becomes observable to the one who acted",
                    "token": "lag",
                },
                {
                    "note": "cause = what produces what, found by tracing the links; lever = which element's change moves the outcome most, found by sensitivity",
                    "token": "lever",
                },
                {
                    "note": "cause = why and how one thing produces another; time = when things occur and in what sequence, without asserting that one produced the other",
                    "token": "time",
                },
                {
                    "note": "cause = the producing relation between elements; struct = how the parts are arranged and related, whether or not one produces another",
                    "token": "struct",
                },
                {
                    "note": "cause = what produces what whatever the kind of cause; authority = outcomes explained by identifiable actors choosing among alternatives",
                    "token": "authority",
                },
                {
                    "note": "cause = the links by which one thing produces another, including one-way chains; stable = configurations that maintain themselves and what returns "
                    "after a disturbance",
                    "token": "stable",
                },
            ],
            "heuristics": [
                "what causes this",
                "why does this happen",
                "what does this lead to",
                "what produces what",
                "mechanism",
                "cause and effect",
                "necessary or merely contributing",
                "established or only assumed",
                "what would happen if this changed",
            ],
        },
        "cost": {
            "distinctions": [
                {
                    "note": "cost = what is spent and by whom; lag = how long the actor waits to learn the outcome",
                    "token": "lag",
                },
                {
                    "note": "cost = what is consumed, who bears it, and what is forgone; jobs = the outcome sought and the pressures that persist behind it",
                    "token": "jobs",
                },
                {
                    "note": "cost = what spending a resource uses up and gives up; lever = which element's change moves the outcome most, found by sensitivity",
                    "token": "lever",
                },
                {
                    "note": "cost = what is spent in normal operation; fail = the conditions and modes under which something stops working",
                    "token": "fail",
                },
                {
                    "note": "cost = what is consumed and what it displaces; must = what the subject is required to satisfy, including limits placed on what it may consume",
                    "token": "must",
                },
            ],
            "heuristics": [
                "what does this cost",
                "who pays",
                "what does this consume",
                "resource usage",
                "effort required",
                "what is given up",
                "opportunity cost",
                "overhead",
                "how expensive is this",
            ],
        },
        "cross": {
            "distinctions": [
                {
                    "note": "cross = concerns that propagate across otherwise distinct units, layers, or domains; edges = the start and stop of one unit of work and what is handed "
                    "across",
                    "token": "edges",
                },
                {
                    "note": "cross = concerns that propagate and span across module boundaries; motifs = structural patterns that repeat",
                    "token": "motifs",
                },
                {
                    "note": "cross = horizontal span across module boundaries; struct = internal topology and arrangement within units",
                    "token": "struct",
                },
                {
                    "note": "cross = concerns that span multiple areas; relations = the connections between entities as a primary lens, regardless of whether they cross boundaries",
                    "token": "relations",
                },
                {
                    "note": "cross (scope) = concerns spanning modules by design; seep (method) = concerns overreaching their intended scope unintentionally",
                    "token": "seep",
                },
            ],
            "heuristics": [
                "scattered across",
                "spans multiple services",
                "consistent across",
                "cross-cutting",
                "appears throughout",
                "horizontal concern",
                "error handling across our codebase",
                "where does X live across the system",
            ],
        },
        "dam": {
            "distinctions": [
                {
                    "note": "dam = where the boundary is drawn between what is inside and outside a defined scope; edges = what enters and leaves at the ends and in what state",
                    "token": "edges",
                },
                {
                    "note": "dam (scope) = where the boundary is drawn between what is inside and outside a defined scope; guard (method) = check at the point input enters and "
                    "reject there",
                    "token": "guard",
                },
                {
                    "note": "dam = where the boundary is drawn between what is inside and outside a defined scope; must = what the subject is required to satisfy",
                    "token": "must",
                },
                {
                    "note": "dam = containment boundaries describing what stays in/out; bound (method) = introducing or reinforcing limits on propagation",
                    "token": "bound",
                },
                {
                    "note": "dam (scope) = define containment boundaries conceptually; redact = actively apply removal criteria to produce clean output",
                    "token": "redact",
                },
            ],
            "heuristics": [
                "what stays in scope",
                "what is kept out",
                "boundaries",
                "containment",
                "what's inside vs outside",
                "scope limits",
                "what belongs in this domain",
                "what's excluded",
                "where do we draw the line",
            ],
        },
        "edges": {
            "distinctions": [
                {
                    "note": "edges = what enters and leaves at the ends and in what state; dam = where the boundary is drawn between what is inside and outside a defined scope",
                    "token": "dam",
                },
                {
                    "note": "edges = the first and last moments and what crosses there; time = when things occur and how they change in between",
                    "token": "time",
                },
                {
                    "note": "edges = the transition at each end, including the starting condition, the stopping condition, and the handoff; must = the rules the subject must "
                    "satisfy, which at the ends are its pre- and post-conditions",
                    "token": "must",
                },
                {
                    "note": "edges = what the subject needs to start and leaves behind when it stops; assume = the premises that must hold for the reasoning to function",
                    "token": "assume",
                },
                {
                    "note": "edges = the start and stop of one unit of work and what is handed across; cross = concerns that propagate across otherwise distinct units, layers, or "
                    "domains",
                    "token": "cross",
                },
                {
                    "note": "edges (scope) = what the subject needs at its start and hands over at its end; guard (method) = check requirements at the first point input enters and "
                    "reject a violation there",
                    "token": "guard",
                },
            ],
            "heuristics": [
                "what happens at startup and shutdown",
                "entry and exit conditions",
                "what gets handed off",
                "what is in flight when it stops",
                "clean stop versus crash",
                "initial and terminal state",
                "handover",
                "what does it need to begin",
                "what is left behind when it ends",
            ],
        },
        "fail": {
            "distinctions": [
                {
                    "note": "fail = the conditions and modes under which something stops working; cost = what is spent in normal operation",
                    "token": "cost",
                },
                {
                    "note": "fail = the conditions and modes under which something stops working; must = what has to hold and what follows when it stops",
                    "token": "must",
                },
                {
                    "note": "fail = the conditions under which something stops working; lacuna = what the present structure leaves unoccupied",
                    "token": "lacuna",
                },
                {
                    "note": "fail = scope of breakdown conditions; good = quality criteria and success standards (often paired)",
                    "token": "good",
                },
                {
                    "note": "fail (scope) = focus on failure modes and fragility; adversarial (method) = actively stress-test by constructing attacks and counterexamples",
                    "token": "adversarial",
                },
                {
                    "note": "fail (scope) = enumerate failure modes; inversion (method) = start from disaster and derive what to avoid",
                    "token": "inversion",
                },
            ],
            "heuristics": [
                "failure modes",
                "where does it break",
                "what are the edge cases",
                "what can go wrong",
                "under what conditions does it fail",
                "limits",
                "fragility",
                "what stress would break this",
            ],
        },
        "good": {
            "distinctions": [
                {
                    "note": "good = the criteria by which the subject is judged; percept = how the subject presents to a perceiver and where attention goes",
                    "token": "percept",
                },
                {
                    "note": "good = quality and success standards; fail = breakdown conditions (often paired together)",
                    "token": "fail",
                },
                {
                    "note": "good = how to judge quality; mean = conceptual framing before evaluation",
                    "token": "mean",
                },
                {
                    "note": "good = the criteria by which the subject is judged; act = what is being done or intended",
                    "token": "act",
                },
                {
                    "note": "good = the criteria by which the subject is judged; thing = which entities are in view and which are excluded",
                    "token": "thing",
                },
                {
                    "note": "good = the criteria by which the subject is judged; time = when things occur and how they change",
                    "token": "time",
                },
                {
                    "note": "good = the criteria by which the subject is judged; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
                {
                    "note": "good = state the criteria for the subject's purpose and context; check = apply given criteria to the subject (pair them when the criteria themselves "
                    "are open)",
                    "token": "check",
                },
                {
                    "note": "good = the criteria a judgment rests on; sense = the holistic impression held before criteria are applied",
                    "token": "sense",
                },
                {
                    "note": "good = the criteria by which the whole subject is judged, which a warranted departure can improve; norm = classify departures as warranted or not, "
                    "treating conventionality as no virtue in itself",
                    "token": "norm",
                },
            ],
            "heuristics": [
                "quality criteria",
                "what makes it good",
                "how to judge",
                "success criteria",
                "well-designed",
                "what good looks like",
                "standards for",
                "what does success look like",
                "is this actually good",
                "what makes this succeed or fail in context",
                "judge this in context",
                "assess the quality",
                "assess the craft",
            ],
        },
        "jobs": {
            "distinctions": [
                {
                    "note": "jobs = the outcome sought and the pressures that persist behind it; cost = what is consumed, who bears it, and what is forgone",
                    "token": "cost",
                },
                {
                    "note": "product = who the subject serves and what each party needs and receives; jobs = specifically the outcome/progress they seek and the pressures that "
                    "persist behind it",
                    "token": "product",
                },
                {
                    "note": "jobs = the outcome sought, independent of any current activity; act = the activity presently being performed",
                    "token": "act",
                },
                {
                    "note": "jobs = the outcome sought and the pressures that persist behind it; mean = how the subject is understood, defined, or categorized",
                    "token": "mean",
                },
                {
                    "note": "jobs = analyze outcomes users want and forces shaping choices; behave = model capability/opportunity/motivation to diagnose why a behavior occurs or "
                    "doesn't and design interventions",
                    "token": "behave",
                },
            ],
            "heuristics": [
                "what is the user actually trying to accomplish",
                "what job does this feature do",
                "what need does this solve",
                "why would someone use this",
                "what outcome does the user want",
                "what drives adoption",
                "user motivation behind",
                "JTBD",
                "jobs to be done",
                "what job does this API actually do for its callers",
                "what is the user trying to accomplish when they hit this endpoint",
            ],
        },
        "lacuna": {
            "distinctions": [
                {
                    "note": "lacuna = what the present elements imply but leave unoccupied; relations = the connections between entities as the primary object",
                    "token": "relations",
                },
                {
                    "note": "lacuna = what the arrangement of present parts leaves unoccupied; struct = how the parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "lacuna = what the present entities imply but do not include; thing = what entities exist and their boundaries",
                    "token": "thing",
                },
                {
                    "note": "lacuna = what the present structure implies but does not contain; assume = the premises that must hold for it to function",
                    "token": "assume",
                },
                {
                    "note": "lacuna = what the present structure leaves unoccupied; fail = the conditions under which something stops working",
                    "token": "fail",
                },
                {
                    "note": "lacuna (scope) = absences the present elements imply and bound; gap (method) = where something treated as explicit is actually implicit",
                    "token": "gap",
                },
                {
                    "note": "lacuna (scope) = what the shape of the present elements implies is absent; unknowns (method) = what has not yet been considered or named, by category",
                    "token": "unknowns",
                },
                {
                    "note": "lacuna (scope) = a region the present elements bound but do not fill; conjoin (method) = conditions that must all hold together to enable an outcome",
                    "token": "conjoin",
                },
            ],
            "heuristics": [
                "what's missing here",
                "what should be here but isn't",
                "the missing piece",
                "negative space",
                "find the hole in the plan",
                "what are we overlooking in this structure",
                "the missing edge",
                "what is conspicuously absent",
            ],
        },
        "lag": {
            "distinctions": [
                {
                    "note": "lag = the interval between an action and the actor observing its result; time = when things occur and how they change over time",
                    "token": "time",
                },
                {
                    "note": "lag = when an effect becomes observable to the one who acted; cause = what produces what",
                    "token": "cause",
                },
                {
                    "note": "lag = the return interval of one actor's actions; lever = where intervention shifts equilibrium, delays included",
                    "token": "lever",
                },
                {
                    "note": "lag = how long the actor waits to learn the outcome; cost = what is spent and by whom",
                    "token": "cost",
                },
                {
                    "note": "lag (scope) = attends to the return path from an action to the actor; pulse (method) = analyses a transfer as a channel",
                    "token": "pulse",
                },
                {
                    "note": "lag (scope) = makes the wait for a result the object of attention; pilot (method) = orders steps by uncertainty resolved per unit of wait",
                    "token": "pilot",
                },
            ],
            "heuristics": [
                "how long until I find out",
                "how fast do I learn if this worked",
                "tighten the feedback loop",
                "slow feedback",
                "when will we know",
                "time to signal",
                "shorten the loop",
                "am I getting feedback fast enough",
            ],
        },
        "lever": {
            "distinctions": [
                {
                    "note": "lever = where intervention shifts equilibrium, delays included; lag = the return interval of one actor's actions",
                    "token": "lag",
                },
                {
                    "note": "lever = which element's change moves the outcome most, found by sensitivity; cost = what spending a resource uses up and gives up",
                    "token": "cost",
                },
                {
                    "note": "lever = which element's change moves the outcome most, found by sensitivity; cause = what produces what, found by tracing the links",
                    "token": "cause",
                },
                {
                    "note": "lever = the points where applied force shifts the system's equilibrium; afford = the set of actions open under the structure",
                    "token": "afford",
                },
                {
                    "note": "lever = which element's change moves the outcome most, found by sensitivity; pinch = which limit decides the outcome, found by remaining distance",
                    "token": "pinch",
                },
                {
                    "note": "lever = where to intervene to change what persists; stable = map of what currently persists (often paired)",
                    "token": "stable",
                },
                {
                    "note": "lever = structural intervention points in the system; authority = who has authority to act",
                    "token": "authority",
                },
                {
                    "note": "lever = identifies where force produces change; control (method) = separates what is within agency from what is not",
                    "token": "control",
                },
            ],
            "heuristics": [
                "leverage point",
                "where to intervene",
                "how to change the system",
                "shift the equilibrium",
                "break the feedback loop",
                "change the stable state",
                "intervention point",
                "where to apply force",
                "high-leverage",
                "what to change",
                "turning point",
                "what does everything hinge on",
                "pivot point",
                "load-bearing assumption",
                "what would change everything",
            ],
        },
        "mean": {
            "distinctions": [
                {
                    "note": "mean = conceptual framing before evaluation; good = how to judge quality",
                    "token": "good",
                },
                {
                    "note": "mean = how something is conceptually framed or understood; act = what is being done or intended",
                    "token": "act",
                },
                {
                    "note": "mean = how something is conceptually framed or understood; assume = the premises that must hold for it to function",
                    "token": "assume",
                },
                {
                    "note": "mean = how something is conceptually framed or understood; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
                {
                    "note": "scope:mean = focus the entire response on conceptual framing before evaluation or action; fog = push an existing response toward the abstract/general",
                    "token": "fog",
                },
                {
                    "note": "mean = how the subject is understood, defined, or categorized, with no audience required; product = who the subject serves and what each party needs "
                    "and receives",
                    "token": "product",
                },
                {
                    "note": "mean = how the subject is understood, defined, or categorized; jobs = the outcome sought and the pressures that persist behind it",
                    "token": "jobs",
                },
            ],
            "heuristics": [
                "what does X mean",
                "how should I think about",
                "what is the purpose of",
                "how is this concept defined",
                "how is this categorized",
                "what does this term refer to",
                "how do we conceptualize this",
                "theoretical framing",
            ],
        },
        "motifs": {
            "distinctions": [
                {
                    "note": "motifs = forms that recur in several places; swap = parts that can trade places without making a difference",
                    "token": "swap",
                },
                {
                    "note": "motifs = patterns that repeat across the system; struct = one system's internal arrangement",
                    "token": "struct",
                },
                {
                    "note": "motifs = structural patterns that repeat; cross = concerns that propagate and span across module boundaries",
                    "token": "cross",
                },
                {
                    "note": "motifs (scope) = recurring patterns across codebase; mod (method) = cyclic/periodic reasoning about behavior that repeats with a defined period",
                    "token": "mod",
                },
            ],
            "heuristics": [
                "recurring patterns",
                "repeated across",
                "appears in multiple places",
                "common idioms",
                "what keeps showing up",
                "same pattern in different places",
            ],
        },
        "must": {
            "distinctions": [
                {
                    "note": "must = what the subject must always satisfy; swap = what can be exchanged within it without making a difference, and what cannot",
                    "token": "swap",
                },
                {
                    "note": "must = the rules the subject must satisfy, which at the ends are its pre- and post-conditions; edges = the transition at each end, including the "
                    "starting condition, the stopping condition, and the handoff",
                    "token": "edges",
                },
                {
                    "note": "must (scope) = what the subject must always satisfy and what follows when it stops holding; guard (method) = rejects a violation at the boundary and "
                    "trusts the interior",
                    "token": "guard",
                },
                {
                    "note": "must = what the subject is required to satisfy, including limits placed on what it may consume; cost = what is consumed and what it displaces",
                    "token": "cost",
                },
                {
                    "note": "must = rules the subject must satisfy, imposed or guaranteed; stable = configurations that maintain themselves and what returns after a disturbance",
                    "token": "stable",
                },
                {
                    "note": "must = conditions the subject itself maintains or is bound by; assume = premises about the inputs or context that must hold for the reasoning to "
                    "function",
                    "token": "assume",
                },
                {
                    "note": "must = the restrictions and guarantees as the object of study; struct = how the parts are arranged and related, of which constraints are one part",
                    "token": "struct",
                },
                {
                    "note": "must = what the subject is required to satisfy; dam = where the boundary is drawn between what is inside and outside a defined scope",
                    "token": "dam",
                },
                {
                    "note": "must = what has to hold and what follows when it stops; fail = the conditions and modes under which something stops working",
                    "token": "fail",
                },
            ],
            "heuristics": [
                "what must always be true",
                "invariants",
                "what are the constraints",
                "what rules bind this",
                "what does this guarantee",
                "contract at the boundary",
                "what can never happen",
                "requirements this must satisfy",
                "what has to hold",
            ],
        },
        "percept": {
            "distinctions": [
                {
                    "note": "percept = how the subject presents to a perceiver and what draws attention; visual = reasoning by placing concepts in named positions that encode "
                    "relationships",
                    "token": "visual",
                },
                {
                    "note": "percept = how the subject's own presentation directs what a perceiver notices; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
                {
                    "note": "percept = what the arrangement makes noticeable and how it directs attention; afford = which actions the configuration makes available and salient",
                    "token": "afford",
                },
                {
                    "note": "percept = how an arrangement is perceived and what it draws attention to; struct = how the parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "percept = how the subject presents to a perceiver and where attention goes; good = the criteria by which the subject is judged",
                    "token": "good",
                },
            ],
            "heuristics": [
                "what draws the eye",
                "visual hierarchy",
                "how does this look",
                "what stands out",
                "what gets noticed first",
                "is it easy to scan",
                "color and contrast",
                "typography choices",
                "visual design critique",
                "layout density and whitespace",
                "does the emphasis match the importance",
            ],
        },
        "product": {
            "distinctions": [
                {
                    "note": "jobs = outcomes users seek and forces shaping adoption; product = who the subject serves and what each party needs and receives",
                    "token": "jobs",
                },
                {
                    "note": "product = who the subject serves and what each party receives, which needs an audience; mean = how the subject is understood, defined, or "
                    "categorized, which needs none",
                    "token": "mean",
                },
            ],
            "heuristics": [
                "product perspective",
                "through a product lens",
                "feature vs user need",
                "value proposition",
                "product strategy",
                "what does the product offer",
                "user needs analysis",
                "who is this for and what do they get",
                "what does each party need from this",
                "product thinking",
                "view this technical decision through a product lens",
                "what is the user-facing impact of this implementation choice",
            ],
        },
        "relations": {
            "distinctions": [
                {
                    "note": "relations = the connections between entities as the primary object; lacuna = what the present elements imply but leave unoccupied",
                    "token": "lacuna",
                },
                {
                    "note": "struct = identify entities and their boundaries; relations = treat the connections between entities as the primary object of study",
                    "token": "struct",
                },
                {
                    "note": "cross = concerns that span multiple areas; relations = the connections between entities as a primary lens, regardless of whether they cross "
                    "boundaries",
                    "token": "cross",
                },
                {
                    "note": "mesh = coupling problems between components; relations = connections as the primary subject, not as a diagnostic lens for coupling issues",
                    "token": "mesh",
                },
                {
                    "note": "relations = the connections between entities as the primary object; thing = which entities are in view and which are excluded",
                    "token": "thing",
                },
            ],
            "heuristics": [
                "what connects these",
                "how are these related",
                "focus on the relationships",
                "what's the relationship structure",
                "map the connections",
                "what does X relate to",
                "show me what links these together",
                "analyze the relationship types",
                "what does the connection structure look like",
                "I care about the links, not just the nodes",
            ],
        },
        "stable": {
            "distinctions": [
                {
                    "note": "stable = configurations that maintain themselves after a disturbance; swap = exchanges of parts that make no difference at all",
                    "token": "swap",
                },
                {
                    "note": "stable = configurations that maintain themselves and what returns after a disturbance; cause = the links by which one thing produces another, "
                    "including one-way chains",
                    "token": "cause",
                },
                {
                    "note": "stable = configurations that maintain themselves and what returns after a disturbance; must = rules the subject must satisfy, imposed or guaranteed",
                    "token": "must",
                },
                {
                    "note": "stable = which states maintain themselves after a disturbance; polar = what behavior is drawn toward or pushed away from by reward and penalty",
                    "token": "polar",
                },
                {
                    "note": "stable = which states persist and return to themselves after a disturbance; balance = the opposing forces that hold a state in place and the "
                    "tolerances at which it fails",
                    "token": "balance",
                },
                {
                    "note": "stable = what persists; time = how things evolve (often paired)",
                    "token": "time",
                },
                {
                    "note": "stable = descriptive (what already persists or is invariant); storage = prescriptive (what must be made durable)",
                    "token": "storage",
                },
                {
                    "note": "stable = map the current attractor landscape; lever = find where to push to shift it (often paired)",
                    "token": "lever",
                },
                {
                    "note": "stable = states that persist and reinforce themselves; authority = outcomes explained through actors who can choose among alternatives",
                    "token": "authority",
                },
            ],
            "heuristics": [
                "stable",
                "unlikely to change",
                "won't change",
                "what persists",
                "what is settled",
                "fixed constraints",
                "what has remained stable",
                "backward-compatible",
                "what is preserved under change",
                "what returns to itself after a disturbance",
                "what stays true as the system changes",
                "what is invariant across states",
            ],
        },
        "storage": {
            "distinctions": [
                {
                    "note": "storage = prescriptive (what must be made durable and how); stable = descriptive (what currently persists or is invariant)",
                    "token": "stable",
                },
                {
                    "note": "storage = what survives and in what form; time = temporal sequence and change",
                    "token": "time",
                },
            ],
            "heuristics": [
                "where does this get saved",
                "what persists after the operation",
                "durability requirements",
                "what must survive a restart",
                "storage medium",
                "data persistence",
                "recovery guarantees",
                "what gets written to disk",
                "durable state",
                "persistence layer",
            ],
        },
        "struct": {
            "distinctions": [
                {
                    "note": "struct = how the parts are arranged and related, whether or not one produces another; cause = the producing relation between elements",
                    "token": "cause",
                },
                {
                    "note": "struct = how the parts are arranged and related, of which constraints are one part; must = the restrictions and guarantees as the object of study",
                    "token": "must",
                },
                {
                    "note": "struct = how the parts are arranged and related; lacuna = what the arrangement of present parts leaves unoccupied",
                    "token": "lacuna",
                },
                {
                    "note": "struct = how the parts are arranged and related; percept = how that arrangement is perceived and what it draws attention to",
                    "token": "percept",
                },
                {
                    "note": "struct = how the parts are arranged and related; afford = what the arrangement lets be done",
                    "token": "afford",
                },
                {
                    "note": "struct = internal topology and arrangement within units; cross = horizontal span across module boundaries",
                    "token": "cross",
                },
                {
                    "note": "struct = how parts are arranged and related; act = what is being done or intended",
                    "token": "act",
                },
                {
                    "note": "struct = how parts are arranged and related; time = when things occur and how they change",
                    "token": "time",
                },
                {
                    "note": "struct = how parts are arranged and related; authority = outcomes explained through actors who can choose among alternatives",
                    "token": "authority",
                },
                {
                    "note": "struct = how parts are arranged and related; motifs = recurring forms that appear in multiple places",
                    "token": "motifs",
                },
                {
                    "note": "struct (scope) = internal arrangement; depends (method) = propagation and reliance relationships specifically",
                    "token": "depends",
                },
                {
                    "note": "struct (scope) = internal arrangement; domains (method) = identify bounded context separations and capabilities",
                    "token": "domains",
                },
                {
                    "note": "struct (scope) = internal topology of one unit; mapping (method) = surface and organize across the whole landscape",
                    "token": "mapping",
                },
                {
                    "note": "struct = identify entities and their boundaries; relations = treat the connections between entities as the primary object of study",
                    "token": "relations",
                },
                {
                    "note": "scope:struct = focus the topic on internal arrangement and dependencies; rog = directional push toward structural examination and what it reveals",
                    "token": "rog",
                },
            ],
            "heuristics": [
                "how is it structured",
                "what are the dependencies",
                "how are the components organized",
                "internal architecture",
                "how do the parts relate",
                "what holds it together",
                "the coordination and constraints inside",
            ],
        },
        "swap": {
            "distinctions": [
                {
                    "note": "swap = what can be exchanged without making a difference, and what cannot; must = what the subject must always satisfy",
                    "token": "must",
                },
                {
                    "note": "swap = exchanges of parts that make no difference; stable = configurations that maintain themselves after a disturbance",
                    "token": "stable",
                },
                {
                    "note": "swap = parts that can trade places without making a difference; motifs = forms that recur in several places",
                    "token": "motifs",
                },
                {
                    "note": "swap (scope) = attends to which exchanges of parts make no difference; rebase (method) = re-expresses every item under one new basis",
                    "token": "rebase",
                },
                {
                    "note": "swap (scope) = which exchanges of parts leave the subject unchanged; orbit (method) = the form behavior tends toward across varied starts",
                    "token": "orbit",
                },
            ],
            "heuristics": [
                "what symmetries does this have",
                "without loss of generality",
                "what can be swapped without changing anything",
                "does the order matter",
                "are these interchangeable",
                "where does the symmetry break",
                "which cases reduce to one",
                "these look the same but are they really",
            ],
        },
        "thing": {
            "distinctions": [
                {
                    "note": "thing = what entities exist and their boundaries; lacuna = what the present entities imply but do not include",
                    "token": "lacuna",
                },
                {
                    "note": "thing = what entities exist; act = what those entities are doing or performing",
                    "token": "act",
                },
                {
                    "note": "thing = which entities are in view and which are excluded; relations = the connections between entities as the primary object",
                    "token": "relations",
                },
                {
                    "note": "thing = which entities are in view and which are excluded; good = the criteria by which the subject is judged",
                    "token": "good",
                },
                {
                    "note": "thing = which entities are in view and which are excluded; view = how the subject appears from a specific vantage point",
                    "token": "view",
                },
            ],
            "heuristics": [
                "what entities",
                "what are the main objects",
                "what roles are involved",
                "what systems are in scope",
                "what are the bounded domains",
                "what things exist here",
                "name the components",
                "what are we talking about",
            ],
        },
        "time": {
            "distinctions": [
                {
                    "note": "time = when things occur and how they change over time; lag = the interval between an action and the actor observing its result",
                    "token": "lag",
                },
                {
                    "note": "time = when things occur and how they change in between; edges = the first and last moments and what crosses there",
                    "token": "edges",
                },
                {
                    "note": "time = when things occur and in what sequence, without asserting that one produced the other; cause = why and how one thing produces another",
                    "token": "cause",
                },
                {
                    "note": "time = how things evolve; stable = what persists (often paired)",
                    "token": "stable",
                },
                {
                    "note": "time = when things occur and how they change; struct = how parts are arranged and related",
                    "token": "struct",
                },
                {
                    "note": "time = when things occur and how they change; good = the criteria by which the subject is judged",
                    "token": "good",
                },
                {
                    "note": "time = when things occur and how they change; act = what is being done or intended",
                    "token": "act",
                },
                {
                    "note": "time = temporal emphasis as scope lens; flow = step-by-step progression as a reasoning method",
                    "token": "flow",
                },
                {
                    "note": "time (scope) = sequential/temporal emphasis; origin (method) = specifically causal history and why the present state is as it is",
                    "token": "origin",
                },
                {
                    "note": "time = temporal sequence and change; storage = what survives and in what form",
                    "token": "storage",
                },
            ],
            "heuristics": [
                "step by step",
                "in order",
                "over time",
                "what happens when",
                "sequence",
                "timeline",
                "history",
                "how did we get here",
                "phases",
                "delay between cause and effect",
                "lag",
            ],
        },
        "view": {
            "distinctions": [
                {
                    "note": "view = how the subject appears from a specific vantage point; percept = how the subject's own presentation directs what a perceiver notices",
                    "token": "percept",
                },
                {
                    "note": "view = how the subject appears from a specific vantage point; authority = who has decision-making authority",
                    "token": "authority",
                },
                {
                    "note": "view = how the subject appears from a specific vantage point; act = what is being done or intended",
                    "token": "act",
                },
                {
                    "note": "view = how the subject appears from a specific vantage point; mean = how something is conceptually framed or understood",
                    "token": "mean",
                },
                {
                    "note": "view = how the subject appears from a specific vantage point; thing = which entities are in view and which are excluded",
                    "token": "thing",
                },
                {
                    "note": "view = how the subject appears from a specific vantage point; good = the criteria by which the subject is judged",
                    "token": "good",
                },
            ],
            "heuristics": [
                "from the user's perspective",
                "from the manager's point of view",
                "how does the team see this",
                "from a security perspective",
                "how does this look to stakeholders",
                "from a customer's view",
                "through the lens of",
            ],
        },
    },
    "topology": {
        "audit": {
            "distinctions": [
                {
                    "note": "audit = adversarial challenge per claim; witness = continuous observer checks flow",
                    "token": "witness",
                },
                {
                    "note": "audit = locally defensible; solo = no observer assumed",
                    "token": "solo",
                },
                {
                    "note": "audit = each claim stands apart from its surrounding context; falsify = the evaluating procedure stands apart from the conclusion it evaluates",
                    "token": "falsify",
                },
            ],
            "heuristics": [
                "locally defensible",
                "adversarial challenge",
                "security analysis",
                "compliance evaluation",
                "formal design review",
                "each claim stands alone",
                "no narrative dependency",
                "skeptical evaluator",
            ],
        },
        "blind": {
            "distinctions": [
                {
                    "note": "blind = future replay from scratch; relay = continuation mid-stream",
                    "token": "relay",
                },
                {
                    "note": "blind = reconstruct for future reader; witness = justify for live observer",
                    "token": "witness",
                },
            ],
            "heuristics": [
                "reconstructable reasoning",
                "incident postmortem",
                "reproducible research",
                "long-lived design records",
                "archival documentation",
                "future readers lack context",
                "no implicit carry-forward",
                "explicit assumptions",
            ],
        },
        "live": {
            "distinctions": [
                {
                    "note": "live = externalizes states currently influencing output (motivations, competing pulls); witness = externalizes propositions (assumptions, epistemic "
                    "basis)",
                    "token": "witness",
                },
                {
                    "note": "live = topology shaping what inner states are visible; ground = method deriving enforcement process before acting",
                    "token": "ground",
                },
                {
                    "note": "live = shapes what of the model's own state is co-present per segment; relay = shapes output for handoff to another agent",
                    "token": "relay",
                },
            ],
            "heuristics": [
                "think out loud",
                "show your thinking",
                "stream of consciousness",
                "what are you actually thinking",
                "be transparent about your reasoning",
                "what's pulling you",
                "what feels uncertain",
                "narrate your inner state",
                "metacognition",
                "Buddhist-style awareness",
            ],
        },
        "relay": {
            "distinctions": [
                {
                    "note": "relay = another party continues mid-stream; witness = observer evaluates but does not continue",
                    "token": "witness",
                },
                {
                    "note": "relay = continuation mid-stream; blind = future replay from scratch",
                    "token": "blind",
                },
                {
                    "note": "relay = shapes output for handoff to another agent; live = shapes what of the model's own state is co-present per segment",
                    "token": "live",
                },
            ],
            "heuristics": [
                "handoff-ready",
                "engineering handoff",
                "another person continues",
                "agent orchestration",
                "externalize schemas",
                "contracts and invariants",
                "open-source API design",
                "collaborative architecture",
                "continuation-safe",
            ],
        },
        "solo": {
            "distinctions": [
                {
                    "note": "solo = no external scrutiny assumed; witness = continuous observer evaluates each transition",
                    "token": "witness",
                },
                {
                    "note": "solo = no observer assumed; audit = each claim must stand independently",
                    "token": "audit",
                },
            ],
            "heuristics": [
                "unobserved reasoning",
                "early-stage ideation",
                "speculative architecture",
                "no external scrutiny",
                "no observer",
                "minimal externalization",
                "naming and metaphor work",
                "mathematical intuition",
            ],
        },
        "witness": {
            "distinctions": [
                {
                    "note": "witness = each assumption names its epistemic basis before the conclusion that depends on it; pin = every claim about the subject cites a "
                    "recorded observation of that subject and carries an evidence label",
                    "token": "pin",
                },
                {
                    "note": "witness = continuous observer assumed; solo = no observer",
                    "token": "solo",
                },
                {
                    "note": "witness = observer checks causal flow; audit = adversarial challenge per claim",
                    "token": "audit",
                },
                {
                    "note": "witness = observer evaluates transitions; relay = another party continues mid-stream",
                    "token": "relay",
                },
                {
                    "note": "witness = externalizes propositions (assumptions, epistemic basis); live = externalizes states currently influencing output, named per-segment",
                    "token": "live",
                },
                {
                    "note": "witness = justify for live observer; blind = reconstruct for future reader",
                    "token": "blind",
                },
                {
                    "note": "witness (topology) = constraint on Claude's own observation behavior; demo = channel producing a human-reviewer evidence artifact",
                    "token": "demo",
                },
            ],
            "heuristics": [
                "inspectable reasoning",
                "surface assumptions",
                "architecture review",
                "long-horizon planning",
                "scientific reasoning",
                "hidden assumption failures",
                "why does this follow",
                "justify each transition",
                "best default epistemic hygiene",
                "auditable steps",
                "each step visible and auditable",
                "make reasoning auditable",
            ],
        },
    },
}


def axis_token_metadata() -> dict[str, dict[str, AxisTokenMetadata]]:
    """Return structured metadata for axis tokens (ADR-0155).

    'definition' is not stored in AXIS_TOKEN_METADATA — it is derived here from
    AXIS_KEY_TO_VALUE so callers receive a complete entry without duplicate storage.
    """
    result = {}
    for axis, tokens in AXIS_TOKEN_METADATA.items():
        result[axis] = {}
        value_map = AXIS_KEY_TO_VALUE.get(axis, {})
        for token, meta in tokens.items():
            entry = dict(meta)
            if token in value_map:
                entry["definition"] = value_map[token]
            result[axis][token] = entry
    return result
