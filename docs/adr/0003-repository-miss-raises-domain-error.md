# 1. Repository misses raise a domain error

- **Status:** Accepted
- **Date:** 2026-11-30
- **Scope:** Journey Management — `JourneyRepository` port contract

## Context

The domain defines the port `JourneyRepository` (the promise the application
layer may rely on). Its lookup operation must define what happens when no
aggregate exists for a given identity. Two styles are common:

- **Silent miss:** return `Journey | None` (Doctrine `find`, PHP `?: null` culture).
- **Loud miss:** return `Journey` and raise a domain error when unknown
  (Laravel `findOrFail`, Python's EAFP idiom).

Facts that constrain the choice:

1. The nearest consumers arrive with the next commands/queries (Add
   Destination, Change Timeframe, …). Every one of them loads the journey by
   id first and has the same interest in a miss.
2. The interfaces layer (later: FastAPI router) must translate a miss to
   HTTP 404 regardless of which style is chosen — the style only changes
   *where* that translation happens.
3. The toolchain has no static type checker (only ruff). A `| None` union
   does not force callers to handle the case; only runtime behavior does.

## Decision

`find_by_id(journey_id: UUID) -> Journey`

- Raises `JourneyNotFoundError` (subclass of `DomainError`, defined in the
  domain layer next to the port's vocabulary) when no aggregate exists for
  the identity.
- Adapters **translate** their storage-level failures into this port error
  (e.g. a `KeyError` from an in-memory dict must never leak through the
  port). The port promises domain vocabulary only.
- The port's docstring states the raise; the repository contract test suite
  enforces it against every adapter.

## Reason (developer rationale)

Failures should be loud and surface at the true location. A lookup is
expected to *return* something; absence is a failure to handle — not a value
to smuggle through. Silent `None` slips past careless callers, while the
error type keeps miss-handling uniform and centralized.

## Alternatives considered

- **`Journey | None`** — rejected: miss-handling scattering across every
  future handler; without a type checker the none-case can slip through;
  silent-`None` misuse fails later at the wrong location
  (`AttributeError` far from the cause).
- **find/get duality** (`find_by_id → Journey | None` *and*
  `get_by_id → Journey` raising) — deferred: added as its own contract
  clause only when a real caller needs quiet-miss semantics; not justified
  by the current slice.

## Consequences

- Application handlers keep straight-line happy paths; the single boundary
  translation (`JourneyNotFoundError` → 404) covers all contexts.
- Every repository adapter (in-memory now, SQLite in Phase 4) must implement
  the explicit miss translation — enforced by the contract suite.
- Errors-as-control-flow is an accepted trade-off; Python idiom supports it.
- Reversal cost is acknowledged: cheap while callers are few, and the port
  signature may grow the duality later as a separate, contract-tested
  clause.
