# 0004 — Type checker and testing: mypy fused into `./dev test`

**Status:** Accepted · **Date:** 2026-12-12

## Context

Pylance flagged a genuine modeling bug that no test can see — `CompanionAdded` appended into a `list[JourneyCreated]`. Python annotations are erased at runtime, so pytest is structurally blind to declarations; the enforcement has to come from a separate tool. A type checker must become a permanent part of our verification. Two open questions: which engine, and where it lives.

## Options considered

| Engine | mypy | pyright |
|---|---|---|
| Same engine as the IDE (Pylance)? | no — occasional disagreement possible | yes — byte-for-byte parity |
| Installation | pure Python, joins uv + container flow unchanged | CLI needs Node.js in container/CI — extra image layer, download step |
| Role model | de-facto industry standard | VS Code-centric |

| Placement | fused into `./dev test` | separate `./dev types` |
|---|---|---|
| Feedback loop | one command, one story | second command to remember and run |
| Triage | test failures and type failures side by side — still legible at our scale | failure classes cleanly separated |
| Right-sized now | yes | separation pays off only when suites and rule sets grow |

## Decision

1. **Engine: mypy** — the pure-Python install keeps the container contract simple; putting Node in the image would buy only an IDE parity we do not need. The gate, not the IDE, is the authority on declarations.
2. **Placement: fused** — `./dev test` = pytest + type check. Testing and type checking stay different activities with different failure vocabularies; they share one command and one answer: *is everything correct?* As the codebase is small and only a limited amount of tests exist the combined implementation has a better ease of use and only if tests grow we would seperate it again to gain a better overview. For now the seperation is YAGNI

## Consequences

- `CI-CD-PLAN.md` §4 documents the fused contract.
- The fused command answers *is everything right?* honestly: it exits 0 **if and only if** pytest **and** mypy both pass. A type finding fails `./dev test` exactly like a failing test.
- Configuration lives in `pyproject.toml`, next to ruff, pytest, and coverage.
- **The split door stays open (YAGNI):** if triage or runtime ever blurs, a `./dev types` split becomes the next step — not taken prematurely.
