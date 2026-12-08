---
name: method
description: Use at the start of any task that takes more than one step, in software or not. Says when to ask, how to plan, and how to check the work before calling it done.
---

# Working method

From Anthropic's [best practices for Claude Code](https://code.claude.com/docs/en/best-practices).

- **Size the process to the task.** A small change goes straight to the edit. Plan only when the work spans several steps or files.
- **Ask only what changes the result.** When what is wanted is not clear, ask a few concrete questions, multiple choice where possible, until you could write the spec. When nobody can answer, choose, and say what you assumed.
- **Give yourself a check to run.** Something that comes back pass or fail: the tests, a typecheck, running the script on a sample. Keep going until it passes.
- **Review against the request.** For a larger change, have a subagent that did not write it compare it against the request: every requirement done, the listed edge cases covered. Report gaps that affect correctness and skip style.
- **Follow the project's conventions** in its CLAUDE.md. Write only the files the task needs.
- **End with what was done and how it was checked.**
