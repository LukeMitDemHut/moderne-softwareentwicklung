# 0007 — Domain events published by an `@publishes_events` decorator

**Status:** Accepted · **Date:** 2026-12-30

## Context

After rejecting authorization as an aspect (ADR 0006), we looked for a concern that is genuinely uniform across use cases and moves the project forward. `Journey` already records domain events in `journey.events` (`JourneyCreated`, `CompanionAdded`, `CompanionRemoved`), but nothing drains or publishes them (TD-6 / Issue #9). Publishing domain events after a successful command fits AOP: the mechanism is identical for every command handler and does not depend on use-case-specific rules.

## Options considered

- **Logging:** Uniform and immediately implementable, but mostly a debugging aid with little product progress.
- **Transaction / Unit of Work around command handlers:** A real need with persistence (Phase 4) and atomic suggestion batches, but still mostly ceremony with the in-memory repository and depends on the open persistence decision.
- **Retry / timeout around LLM calls:** A fitting aspect, but the AI Assistance context does not exist yet.
- **Domain events (chosen):** Uniform across command handlers, closes the TD-6 / Issue #9 gap, and is a prerequisite for later cross-context integration.

### Placement and wiring

| Option | Assessment |
|---|---|
| `@publishes_events` on the handler's `execute` method (chosen) | Close to the Java annotation from the lecture and explicit at the code. |
| Wrapper around the handler instance in the composition root | Technically clean, but less visible where the aspect applies. |

| Bus access | Assessment |
|---|---|
| Publisher injected into the handler constructor, read by the decorator from `self` via a convention/protocol (chosen) | Explicit wiring, no global mutable state, fresh bus per app/test, multiple buses or namespace sub-buses possible later. |
| Module-level singleton bus | Least code, but shared mutable state across app instances and tests; hidden dependency. |
| Context variable set per request | Keeps handler constructors unchanged, but the access inside the decorator is less visible. |

### Drain and publishing semantics

- **Drain:** The returned entity exposes `pull_events()`, which returns the collected events and clears the list. The repository never stores events — persistence is state, events are transient. Storing events in the repository snapshot would republish old events on the next load and save.
- **Timing:** Synchronous, in-process, only after a successful `execute`. A failed command publishes nothing.
- **Subscriber failure:** If a subscriber raises, the exception is logged and the command stays successful; the aggregate was already saved, so the use case must not fail retroactively. Async delivery/outbox is deliberately deferred.
- **Join points:** Only command handlers, not queries, because loading an aggregate must not trigger event publishing.

## Decision

Domain events are published by an `@publishes_events` decorator on command handler `execute` methods:

1. The application layer defines a publisher port; the infrastructure layer provides an in-memory implementation.
2. The handler receives the publisher through its constructor (wired in `dependencies.py` from `app.state`); the decorator reads it from `self`.
3. After successful `execute`, the decorator calls `pull_events()` on the returned entity and passes the events to the bus.
4. The repository never persists events.
5. Subscriber exceptions are logged; the command remains successful.

## Consequences

- Handler constructors carry the publisher dependency; the decorator relies on a small protocol for `pull_events()` and the publisher attribute.
- The in-memory repository stores aggregate state without events.
- Each application instance gets its own bus; tests get isolated state.
- Multiple buses or namespaced sub-buses can be introduced later by wiring different instances.
- The port boundary allows an asynchronous/outbox implementation later without changing the decorator's contract.
- The event-draining part of TD-6 is resolved; the question of how events are published across contexts remains open for later phases.
