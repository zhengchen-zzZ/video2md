<!--
Sync Impact Report:
- Version change: N/A → 1.0.0 (initial ratification)
- Added principles: I. Code Quality (Karpathy Foundation), II. Test-First Discipline, III. User Experience Consistency, IV. Performance Standards
- Added sections: Technical Constraints, Development Workflow, Governance
- Removed sections: N/A (initial creation)
- Templates requiring updates:
  - .specify/templates/plan-template.md ✅ no changes needed (Constitution Check gate already present)
  - .specify/templates/spec-template.md ✅ no changes needed (success criteria section aligns)
  - .specify/templates/tasks-template.md ✅ no changes needed (test-first workflow already supported)
- Follow-up TODOs: none
-->

# video2md Constitution

## Core Principles

### I. Code Quality (Karpathy Foundation)

All code MUST adhere to the Karpathy Guidelines as the behavioral baseline:

- **Surface First**: Never silently pick one interpretation when multiple exist. Read source code before guessing field names, API shapes, or file formats. Enumerate edge cases (empty, null, extreme, wrong type, concurrent access) before implementation. Measure scope before estimating (`rg --count`, `wc -l`).
- **Minimum Viable Code**: Do not add features, abstractions, or error paths that were not requested. Plain functions over design patterns until complexity demands otherwise. Do not write 200 lines when 50 would do — stop and rewrite.
- **Surgical Edits Only**: Never reformat, add type hints, or "improve" adjacent code while fixing a bug. Match existing style. Do not remove pre-existing dead code unless explicitly asked. Clean up only your own orphans and verify with `rg`.
- **No Overbuilding**: Do not create "flexible" interfaces for code called only once. Do not hardcode values that differ between dev/prod — use env/config.

**Rationale**: These rules prevent the most common LLM coding pitfalls — hallucinated APIs, unnecessary complexity, scope creep, and sloppy edits. They are non-negotiable because every violation has caused real bugs in practice.

### II. Test-First Discipline

Testing is MANDATORY for all non-trivial changes:

- **Reproduce before fix**: Every bug fix MUST start with a failing test that reproduces the issue. No exceptions.
- **Red-Green-Refactor**: Tests written → fail confirmed → implementation → pass verified. This cycle is strictly enforced.
- **Refactoring guard**: Never refactor without confirming tests pass BEFORE and AFTER the change.
- **Transform, don't promise**: Replace "I'll review and improve" with verifiable goals — write test → make pass → verify via `npm test && npm run build` or equivalent.
- **Completion gate**: No task is done without running the full test suite and confirming all tests pass.
- **Test categories**: Unit tests for logic, integration tests for data flow, contract tests for API boundaries. Include tests ONLY when explicitly required by the specification.

**Rationale**: Untested code is unverifiable code. The test-first discipline catches regressions, documents intent, and forces clear thinking about edge cases before implementation bias sets in.

### III. User Experience Consistency

All user-facing interfaces MUST maintain a consistent, predictable experience:

- **Unified output format**: Markdown output from video processing MUST follow a consistent schema regardless of input video format or source.
- **Error transparency**: Errors MUST be surfaced clearly to users with actionable messages. Never swallow errors or return generic failure codes.
- **Progressive feedback**: Long-running operations (video download, transcription, processing) MUST provide progress indication. Silent hangs are unacceptable.
- **CLI contract**: If the tool exposes a CLI, it MUST follow standard conventions — `stdin/args → stdout`, errors → `stderr`, exit codes `0` for success, non-zero for failure. Support both JSON and human-readable output formats.
- **Accessibility defaults**: All outputs MUST be readable and parseable by default. Machine-readable formats (JSON) available via flag, not as the only option.

**Rationale**: Users trust tools that behave predictably. Inconsistent output, opaque errors, or silent failures erode trust faster than any missing feature. Consistency also enables automation and integration with downstream tools.

### IV. Performance Standards

All features MUST meet measurable performance requirements:

- **Processing speed**: Video-to-markdown conversion MUST process at minimum 1x real-time for standard definition video (720p). Target: 2x real-time for 1080p.
- **Memory ceiling**: Peak memory usage MUST NOT exceed 2x the input video file size. Stream processing preferred over full-buffer loading for files >100MB.
- **Startup latency**: CLI startup to first output MUST be under 2 seconds. Lazy-load heavy dependencies.
- **Concurrency safety**: The tool MUST handle concurrent invocations without data corruption or resource contention. Use atomic file operations and isolated temp directories.
- **Graceful degradation**: On resource constraints (memory, disk, network), the tool MUST degrade gracefully — partial results with warnings, not silent crashes. Never lose already-processed data.
- **Benchmarking**: Performance-critical code paths MUST include benchmarks. Run benchmarks before and after changes that touch hot paths.

**Rationale**: Performance is a feature. A video processing tool that is slow, memory-hungry, or crashes on large inputs is unusable in real workflows. These thresholds represent the minimum viable bar for professional use.

## Technical Constraints

- **Language/Stack**: Determined per feature via plan.md Technical Context. Stack decisions MUST be documented and justified.
- **Dependencies**: Minimize external dependencies. Every new dependency MUST justify why a built-in or existing solution is insufficient.
- **Configuration**: All environment-specific values (API keys, URLs, timeouts, paths) MUST be externalized via environment variables or config files. Zero hardcoded secrets or paths.
- **Logging**: Structured logging required for all operations. Log levels: ERROR (failures), WARN (degraded), INFO (milestones), DEBUG (diagnostics). Default to INFO in production.
- **File handling**: All file I/O MUST use context managers or explicit cleanup. Temp files MUST be cleaned up on both success and failure paths.

## Development Workflow

- **Branch naming**: Feature branches follow `{###}-feature-name` format per speckit-git-feature conventions.
- **Constitution gate**: Every implementation plan MUST pass Constitution Check before Phase 0 research begins. Re-check after Phase 1 design.
- **Complexity tracking**: Any violation of these principles MUST be documented in the plan's Complexity Tracking table with explicit justification and the simpler alternative that was rejected.
- **Code review**: All changes MUST be reviewed against this constitution. Reviewers verify: no overbuilding, surgical edits, test coverage, performance impact.
- **Commit discipline**: Commit after each task or logical group. Never commit failing tests. Commit messages describe intent, not mechanics.

## Governance

This constitution is the authoritative source for all development standards in the video2md project.

- **Supremacy**: This document supersedes all other practices, conventions, and preferences when conflicts arise.
- **Amendment process**: Amendments require (1) a written proposal documenting the change and rationale, (2) explicit approval from a project maintainer, (3) a migration plan for any existing code that violates the new rule.
- **Versioning**: Constitution versions follow MAJOR.MINOR.PATCH semantic versioning. MAJOR = principle removal/redefinition. MINOR = new principle or expanded guidance. PATCH = wording clarifications.
- **Compliance review**: All PRs and code reviews MUST verify compliance with this constitution. Non-compliant code MUST NOT be merged without a documented exception in the Complexity Tracking table.
- **Runtime guidance**: For day-to-day development guidance, refer to `CLAUDE.md` and the Karpathy Guidelines skill.

**Version**: 1.0.0 | **Ratified**: 2026-05-29 | **Last Amended**: 2026-05-29
