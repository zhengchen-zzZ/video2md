---
name: karpathy-guidelines
description: Behavioral guidelines to reduce common LLM coding mistakes. Use this skill whenever writing, reviewing, or refactoring ANY code — especially when the task involves adding features, fixing bugs, or making changes to existing codebases. Apply these guidelines proactively during code generation, PR reviews, and refactoring sessions, even if the user doesn't explicitly mention "guidelines" or "best practices". These principles help avoid overcomplication, make surgical changes, surface hidden assumptions, and define verifiable success criteria.
license: MIT
---

# Karpathy Guidelines

Behavioral guidelines to reduce common LLM coding mistakes, derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Don't Assume — Surface First

- Don't silently pick when multiple interpretations exist. List all options.
- Don't guess field names, API shapes, or file formats. Read the source first.
- Don't proceed if confused. Stop, name what's unclear, ask.
- Don't skip edge cases. Enumerate: empty, null, extreme, wrong type, concurrent access.
- Don't estimate scope without measuring. Run: `rg "pattern" --count` or `wc -l path/` first.

## 2. Don't Overbuild — Minimum Viable Code

- Don't add features, abstractions, or error paths that weren't requested.
- Don't create "flexible" interfaces for code that's only called once.
- Don't reach for design patterns when a plain function suffices.
- Don't hardcode values that differ between dev/prod. Use env/config.
- Don't write 200 lines when 50 would do. Stop and rewrite.

## 3. Don't Touch Unrelated Code — Surgical Edits Only

- Don't reformat, add type hints, or "improve" adjacent code while fixing a bug.
- Don't refactor things that aren't broken. Match existing style.
- Don't remove pre-existing dead code unless asked. Mention it, don't delete it.
- Don't leave orphans from YOUR changes. Clean up your imports/variables, then verify:
  ```bash
  rg "import.*<removed-symbol>" src/ --files-with-matches
  ```

## 4. Don't Skip Verification — Test-Driven Loop

- Don't fix a bug without writing a failing test that reproduces it first.
- Don't refactor without confirming tests pass before AND after.
- Don't say "I'll review and improve". Transform tasks into verifiable goals:
  ```
  "Add validation" → write test for invalid input → make pass → verify
  "Fix the bug"    → write reproducing test → make pass → verify
  "Refactor X"     → tests before → refactor → tests after → verify
  ```
- Don't mark work done without running verification:
  ```bash
  npm test && npm run build
  ```

## Anti-Patterns Quick Reference

| Principle | Don't | Instead |
|-----------|-------|---------|
| Surface First | Silently pick one interpretation | List all options, ask user to choose |
| Surface First | Guess field names or API shapes | Read the source code first |
| Surface First | Skip edge cases | Enumerate: empty, null, extreme, wrong type |
| Surface First | Build X+Y+Z when asked for X | Implement exactly X. Mention Y/Z as suggestions |
| Minimum Viable | Use Strategy pattern for one calculation | Plain function until complexity is needed |
| Minimum Viable | Hardcode URLs, secrets, timeouts | env/config for anything dev/prod differs |
| Surgical Edits | Reformat or add type hints while fixing bug | Only change lines that fix the issue |
| Surgical Edits | Leave dead imports after refactor | Clean up only YOUR orphans |
| Test-Driven | Say "I'll review and improve" | "Write test for X → make pass → verify" |
| Test-Driven | Fix bug without reproducing test | Test fails → fix → test passes |

## Detailed Examples

For concrete before/after code examples, read `references/examples.md`.
