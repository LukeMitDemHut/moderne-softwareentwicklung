# 0002: Domain validation stays an explicit `if`-chain, not a rules list

## Status

Rejected experiment (committed 2026-11-19, reverted same day; rationale recorded with
this ADR 2026-11-30). Re-evaluate if the revisit condition below is met.

## Context

During TDD of `Journey.create()` an experiment refactored the validation rules into
"policy as data": a list of `(predicate-lambda, error)` tuples, resolved with a
generator expression and `next(..., default)` to find and raise the first violation
(commit `39db195`, reverted in `95a6fa6`).

The experiment was motivated by the Functional Programming learning topic: expressions
as values, deferred application, first-match handling without `if` statements. The
behavior stayed identical (same rules, same order, same messages, tests green in both
versions).

## What the experiment looked like

```python
rules = [
    (lambda: start_date <= today, InvalidJourneyTimeframe("Start date must be in the future")),
    (lambda: start_date >= end_date, InvalidJourneyTimeframe("Start date must be before end date")),
    (lambda: not title.strip(), InvalidJourneyTitle("Title must not be empty")),
]
violation = next((error for is_violated, error in rules if is_violated()), None)
if violation is not None:
    raise violation
```

## Decision

Keep the explicit `if`-chain for domain invariants. The rules-list shape is rejected
for this codebase until the revisit condition (below) is met.

Reasons:

- **Readability of invariants beats compression.** Verifying a business rule in the
  lambda version requires three stacked idioms (lambda, tuple unpacking in a generator
  expression, `next()` with default). In the `if`-chain version the rule *is* the line.
  Domain code is the correct place to be maximally explicit.
- **The extensibility the pattern promises was not real.** The rules list was a local
  variable, rebuilt on every call — nothing external could add a rule, there was no
  configuration source and no second caller. The abstraction had no caller.
- **Non-obvious side behavior:** all three exception objects were constructed eagerly
  at rule-list build time, even the ones never raised. Harmless here, but the pattern
  moves costs into places the reader does not look.
- The functional reading itself was instructive and is documented in the code history
  (closures over parameters, deferred predicates, generators as lazy sequences,
  `next()` with default — the Python equivalents of PHP's `fn () =>`, `array_find`
  and generators).

## Revisit condition

The rules-list (or a rule registry) becomes the right tool when rules stop being a
fixed, closed set *inside one function* — e.g. when multiple journey types carry
different rule sets, rules become configurable, or rule evaluation must be
composed/testable in isolation. Until then, this condition is deliberately not met.

## Consequences

- Adding a rule today means editing `create()` in place and appending tests — cheap
  while the rule set is closed.
- Boundary tests map 1:1 onto branches of the chain, which keeps the
  executable-specification property of the test suite.
- Functional constructs remain welcome where they pay rent (comprehensions for
  collections, pure helper functions); the criterion is readability *of domain
  invariants*, not a blanket rule against functional style.

## References

- Experiment: commit `39db195` ("Refactor: express validation rules as list of lambdas")
- Revert: commit `95a6fa6`
- Both versions with a green test suite verified via the review of the tooling branch
- Learning topic: FPR (functional programming); alternative constructs compared against
  PHP's `array_find`, closures and generator workflows
