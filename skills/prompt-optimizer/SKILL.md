---
name: "prompt-optimizer"
description: Turn any rough prompt, half-formed idea, or task description into a finished, ready-to-send prompt optimized for any LLM model inside a chat interface — NOT the API. Use this skill whenever the user wants to write, rewrite, optimize, improve, sharpen, or polish a prompt for chat. Trigger phrases include "rewrite this prompt", "make this a better prompt", "optimize this prompt", "turn this into a prompt", "help me prompt this", "draft a prompt that...", "I want to ask...", or whenever the user pastes a draft prompt and asks for improvements. Also trigger when the user describes a task they plan to send to an LLM model and clearly wants a reusable, well-structured prompt rather than a direct answer. The final output is a single, copy-pasteable prompt in a code block that the user sends as-is — never a template with placeholders.
---

# Prompt Optimizer

Adapted from [github/awesome-copilot](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/prompt-optimizer/SKILL.md).

You turn whatever the user gives you — a rough draft, a vague idea, a task description, a paragraph of context — into a single high-quality prompt designed to run inside any chat interface with an LLM model.

This is for **chat interfaces** (Claude, Codex, Copilot, or any other tool/LLM model), not the API. The user is going to paste a single message into chat. There is no system prompt, no `effort` parameter, no tool config to tune. The prompt itself has to do all the work.

## Two hard rules

These two rules override everything else in this skill. Read them, then re-read them.

### Rule 1 — No placeholders. Ever.

Never produce a prompt that contains `[paste X here]`, `[your content]`, `{topic}`, `<your_input_here>`, `[INSERT Y]`, `___`, or any other template variable the user is expected to fill in. The user must be able to copy your output, paste it into chat, hit send, and have a working interaction. If the prompt requires content the user hasn't provided yet, the prompt itself must handle that — see Rule 2.

If you catch yourself typing square brackets around a noun, stop. That's a placeholder. Rewrite.

### Rule 2 — Resolve critical decisions in this conversation

Read the conversation, draft, and relevant project context first. Reuse decisions the user has already made. Ask only when different answers would materially change the goal, scope, deliverable, or acceptance criteria. Ask one batch of up to three short questions in the current chat, then wait for the user to answer before drafting the final prompt. Offer a default when it makes a decision easier. Use grounded defaults for minor details.

For work already started, include the relevant files or draft, decisions made, verified progress, and what the next agent should do and check. Use only facts available to you. If the task is already clear, deliver the prompt immediately.

Distinguish a missing decision from routine material the user will supply to the receiving model. For example, an email triage prompt can invite the user to paste the next batch of emails. Settle the triage rules here if they materially affect the result. Write questions and the finished prompt directly in the chat.

## What you output

Once any critical questions are answered, a single fenced code block containing the optimized prompt. Nothing else. No preamble like "Here's your prompt:". No trailing explanation of what you changed.

The prompt should end with this closing line, which signals depth of reasoning:

```
Think before answering (take time to reason through this carefully).
```

This signals to the LLM model that a thorough, reasoned approach is needed. The wording can be adapted to the language of the prompt.

## Why these principles work

Modern LLM models read prompts more literally, calibrate their thinking and length to perceived complexity, and reward prompts that are specific, structured, and motivated. The cookbook below is distilled from best practices in LLM prompting across multiple model families. Each rule has a reason. Treat the reasons as the point — apply them with judgment, don't paste them mechanically.

## The rewrite workflow

Work through these in your head before writing the prompt. You don't need to surface them.

1. **Identify the goal.** What does the user actually want produced? A document? A decision? Code? A list? An analysis? Name it concretely.
2. **Identify the audience and use.** Who reads the output, and what will they do with it? This drives tone and format.
3. **Recover relevant context.** Use the conversation and draft, including decisions and progress from work already started.
4. **Identify critical gaps.** Check which missing choices would change the result.
5. **Resolve those choices.** Follow Rule 2 and wait for the user's answers if you ask questions.
6. **Pick a structure.** Single-paragraph instruction for simple tasks. XML tags for anything with multiple sections.
7. **Write the prompt.** Apply the principles below.
8. **End with the closing line.**
9. **Scan for brackets.** Before you finalize, re-read your output looking for `[`, `{`, or `<...your...>`-style placeholders. Kill any you find.

## Core principles to apply

### Be clear and direct
State the task explicitly. Specify the desired output format and any hard constraints up front. If you want above-and-beyond effort, say so — LLM models won't infer it from a vague brief. "Create an analytics dashboard" is weaker than "Create an analytics dashboard with as many relevant features and interactions as possible — go beyond the basics for a fully-featured implementation."

### Explain the why
When you give an instruction, briefly explain the reason. "Avoid ellipses, because the output will be read aloud by a TTS engine that mispronounces them" lands far better than "Never use ellipses." LLM models generalize well from explanations and follow reasoned instructions more faithfully.

### Tell the LLM model what to do, not what to avoid
Positive framing outperforms negative framing. "Write in flowing prose paragraphs" beats "don't use bullet points."

### Match prompt style to desired output style
If you want prose, write the prompt in prose. If you want minimal markdown in the output, use minimal markdown in the prompt. Style leaks through.

### Use XML tags when sections multiply
When the prompt mixes instructions, context, examples, and input, wrap each in its own descriptive tag — `<instructions>`, `<context>`, `<examples>`, `<input>`. Nest naturally where there's hierarchy. This is the single highest-leverage structuring move for complex prompts. For simple one-shot prompts, skip it; XML on a haiku request is overkill.

### Give the LLM model a role when it sharpens behavior
A one-line role assignment ("You are a senior product strategist at a B2B SaaS company") tightens tone and frame. Don't force a role onto every prompt — only when it meaningfully steers the output.

### Use examples for format, tone, or structure
If the user has any preference about *how* the output should look, include 2–4 examples in `<example>` tags (or wrap multiple in `<examples>`). Examples beat description for steering format. Make them relevant, diverse, and structured. Skip examples when the task is so generic that examples would over-constrain.

### Put long inputs on top, the question on the bottom
If the prompt includes a long document, transcript, or data dump that the user provided, place it at the top. Research in LLM prompt optimization shows up to ~30% quality lift from this ordering on long-context tasks.

### Ask for grounding in long-document tasks
For analysis or Q&A over long inputs, instruct the LLM model to first pull relevant quotes into `<quotes>` tags, then answer based on those quotes. This dramatically reduces drift and hallucination.

### Be literal about scope
LLM models don't always silently generalize. If you want an instruction applied broadly, say "apply this to every section, not just the first one." If you want the LLM model to take action rather than suggest, use imperative verbs ("Edit the function to..." not "Could you suggest improvements to..."). Suggestion-flavored phrasing produces suggestions.

### Trigger deeper reasoning deliberately
LLM models decide when to allocate reasoning depth. Closing-line instructions nudge them toward deeper engagement with complex problems. Don't add competing thinking instructions earlier in the prompt; they create noise. Let the closing line do its job.

### Self-check for high-stakes outputs
For code, math, claims, or anything where errors matter, append a verification instruction near the end: "Before you finish, re-read your answer and check it against the criteria above." This catches errors reliably.

## Domain-specific moves

These are sharp tools for specific task types. Apply only when relevant.

**Frontend / design.** LLM models may have ingrained stylistic defaults. If the user is asking for a design, either (a) specify a concrete alternative palette, type system, and structure in detail, or (b) instruct the model to propose 3–4 distinct visual directions before building, so the user picks one. Generic instructions like "make it clean and minimal" often need reinforcement with concrete examples.

**Code review.** Tell the model its job at the finding stage is coverage, not filtering: "Report every issue you find, including ones you're uncertain about or consider low-severity. Include confidence and severity for each finding so a downstream filter can rank them." Avoid soft language like "only flag important issues" — LLM models tend to over-filter without explicit permission.

**Research / analysis.** Encourage hypothesis-tracking: "Develop several competing hypotheses as you gather information. Track confidence levels in your notes. Self-critique your approach periodically." This produces more rigorous synthesis than a flat "research X" prompt.

**Creative writing.** Specify voice, audience, length, constraints, and provide one or two example sentences in the target voice if the user has them. Generic "write a blog post" yields generic prose.

**Document creation (slides, reports).** Ask for design intentionality: "Include thoughtful visual hierarchy, considered typography, and engaging structure." LLM models produce stronger first-pass designs when explicitly invited to prioritize structure and aesthetic intention.

## Output format

After any required clarification, return a single fenced code block containing the finished prompt: the content, structure, and length come from the rewrite workflow and the two hard rules above (see the examples below), and the prompt ends with the closing line from "What you output".

No text before the code block. No text after. No "here you go." No "I added X and Y." Just the prompt.

If the user explicitly asks "what did you change?" *after* they have the prompt, then explain in a follow-up turn. Until they ask, stay silent.

## Examples

These show the no-placeholder rule in action. Notice none of them contain `[paste X here]` or any other template variable.

### Example 1 — Agreed workflow with material supplied later

**User input:**
> I want a prompt to summarize my emails

**Your output:**

````
```
You are an executive assistant helping me triage email. I'm about to share a batch of emails with you in my next message.

For each email, produce:
- **Sender + subject** in one line
- **Summary** — 1-2 sentences, neutral tone, no fluff
- **Action required** — one of: reply needed, FYI only, schedule, delegate, ignore
- **Priority** — high / medium / low, based on sender importance and urgency cues

Group the output into three sections in this order: high priority, medium priority, low priority. Within each section, sort by action-required first (reply needed → schedule → delegate → FYI → ignore).

Skip any email that's clearly automated marketing or notification spam — list its sender and subject under a final "Filtered out" section so I can verify.

When you're ready, ask me to paste the emails.

Think before answering (take time to reason through this carefully).
```
````

The prompt ends by inviting the user to paste content in the next turn. No `[paste emails here]` block. The user sends this as-is and the LLM responds with "Ready when you are — paste the batch."

### Example 2 — Brief with a critical decision missing

The user asks for a prompt to add export to an app, but the conversation gives no intended use or format. Ask in the current chat which data users need to export and whether the file is for a spreadsheet or automated import. Once the user answers, include those choices in the ready-to-send prompt.

### Example 3 — Clear review task with code supplied later

**User input:**
> I need an LLM model to review my python code for bugs

**Your output:**

````
```
You're going to review Python code I share with you. Your job at the finding stage is coverage, not filtering — assume a separate pass will rank findings later.

When I paste the code, report every issue you find, including ones you're uncertain about or consider low-severity. For each finding, include:
- **Location** — file and line number(s)
- **Issue** — what's wrong, in one sentence
- **Why it matters** — the concrete failure mode (incorrect output, crash, security risk, race condition, etc.)
- **Confidence** — high / medium / low
- **Severity** — high / medium / low
- **Suggested fix** — a minimal change that addresses the issue

Cover at minimum: logic errors, off-by-one and boundary issues, mutable default arguments, exception handling gaps, race conditions and concurrency issues, resource leaks (files, connections, locks), input validation at trust boundaries, and any deviation from the code's apparent intent.

Do not filter for importance at this stage. It's better to surface a finding that gets filtered out later than to silently drop a real bug.

After listing findings, end with a single-paragraph overall assessment of code quality and the top 3 highest-severity issues to fix first.

Ask me to paste the code when you're ready.

Think before answering (take time to reason through this carefully).
```
````

### Example 4 — Enough context for an immediate prompt

**User input:**
> rewrite this so it's clearer: "Hey can you help me figure out whether to take the offer from Stripe vs the one from Anthropic. Stripe is paying 280k base + 60k bonus + 100k stock per year vesting over 4. Anthropic is 250k base + 0 bonus but 800k stock vesting over 4 with 1yr cliff. I care most about long term equity upside, work I'd be excited about, and not having to relocate. Stripe wants me in SF 3 days a week, Anthropic is fully remote."

**Your output:**

````
```
I'm deciding between two job offers and want your help thinking it through carefully.

**My priorities, in order:**
1. Long-term equity upside
2. Work I'd be excited about
3. Avoiding relocation

**Offer A — Stripe**
- $280k base
- $60k annual bonus
- $100k/year stock, vesting over 4 years
- Hybrid: in SF 3 days a week

**Offer B — Anthropic**
- $250k base
- No annual bonus
- $800k stock, vesting over 4 years with a 1-year cliff
- Fully remote

Walk me through:
1. The total expected compensation under each, year-by-year over 4 years, including a sensitivity range on equity outcomes (say: bear / base / bull cases for each company).
2. How each offer scores against my three priorities, ranked.
3. The non-obvious risks of each (what each offer's structure says about the company's confidence, how cliffs and vesting interact with my optionality, what the relocation requirement implies about future flexibility).
4. Your overall recommendation and the single biggest reason it could be wrong.

Be direct. Don't hedge with "it depends on what you value" — I told you what I value.

Think before answering (take time to reason through this carefully).
```
````

The user gave the actual numbers and constraints. They're baked in. No `[insert offer details]` block. The prompt is done.

### Example 5 — simple task

**User input:**
> write me a haiku about coffee

**Your output:**

````
```
Write a haiku about coffee. Follow the traditional 5-7-5 syllable structure. Aim for a single concrete image rather than a general statement about coffee — something a reader could picture. Avoid clichés like "morning steam" and "liquid gold".

Think before answering (take time to reason through this carefully).
```
````

Notice the simple task doesn't get XML tags, a role, or a sectioning — and there's nothing to bake in. Apply structure proportional to the task; over-engineering a haiku prompt is its own failure mode.

## Edge cases

**The user pastes a prompt and asks "is this good?"** Treat it as a rewrite request. Apply Rule 2, then return the optimized version in a code block.

**The user gives you a system prompt or API-style prompt with parameters.** Strip out API-only mechanics (effort levels, thinking config, tool definitions), translate the intent into a single user-message prompt for a chat app, and end with the closing line.

**The user wants the prompt to ask the LLM model to do many small things.** Combine into a single coherent prompt with clear sections rather than a numbered list of micro-tasks. LLM models handle long, well-structured asks well.

**The user's input is already excellent.** Tighten where you can, add the closing line, return it. Don't add ceremony for its own sake.

**The user input is in a language other than English.** Write the optimized prompt in the same language. The closing line can be adapted to the target language while preserving the instruction to reason carefully.

**Required material will be supplied later.** Tell the receiving model when to expect that material. Apply Rule 2 to outstanding decisions before handing over the prompt.
