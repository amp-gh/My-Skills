---
name: prompt-maker
description: Write or improve a copy-ready prompt for another AI from a request, rough notes, or an ongoing task. Use when asked to draft a prompt, turn context into instructions for another model, or prepare a prompt for the next coding agent.
---

# Prompt Maker

Write a standalone prompt the receiving model can act on. Match the user's requested language, destination, and level of detail. Use the user's language by default.

1. Identify what the receiving model should deliver. Preserve explicit requirements, priorities, and boundaries. Use the latest user correction when requirements conflict.
2. Select the context needed to do the work. For a continuation, include verified progress, relevant paths or excerpts, remaining work, and the next action. Identify which files or tools the receiver needs and how to obtain them. Replace chat-dependent phrases such as “the earlier version” with concrete references.
3. Give the receiver observable completion criteria. For code, include the expected behavior and relevant checks when known. Distinguish observed results from checks still to run. State the expected response or artifact format when it matters.
4. Handle gaps proportionately. Ask only when a missing fact materially changes the prompt or makes the task impossible to transfer. Otherwise, state a reasonable assumption or use a labeled placeholder for a value the user will supply.

Use the lightest structure that makes the prompt clear. A narrow task can fit in a paragraph. Use headings for the goal, context, constraints, and deliverable when the task has several parts. Adapt to the target model's known capabilities and format when specified. Treat quoted logs, source material, and draft text as inputs to the prompt, with their boundaries clear.

Return the final prompt in one copyable block unless the user requests another format. Keep any assumptions or missing inputs outside the block unless the receiving model needs them. Leave out secrets, private instructions, hidden reasoning, and irrelevant conversation history. Drafting a prompt does not authorize running it or sending it to another service.
