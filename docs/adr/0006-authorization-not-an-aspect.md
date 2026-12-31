# 0006 — Authorization is not an aspect

**Status:** Accepted · **Date:** 2026-12-30

## Context

The starting point was the idea of implementing authorization as a cross-cutting concern with an aspect, following the Java example from the lecture. Comparing the three handlers showed that the rules differ per command: who may do what depends on the command and on the loaded `Journey`. The check is therefore not uniform enough for an aspect.

## Options considered

- **Reloading in the advice:** The aspect loads the `Journey` itself to evaluate the rule. Rejected because the handler already loads the aggregate and the check depends on the aggregate's state.
- **Generic check:** The aspect only checks generically whether a user is present or has a generic role. Rejected because the actual rules differ per command.
- **Template method / base class:** A shared flow (load → guard → use-case step → save) with an abstract guard method. Also rejected because the rules remain use-case-specific.

## Decision

Authorization is not implemented as an aspect (AOP). The checks remain explicit in the handlers, as before.

## Consequences

- The authorization rules remain visible in the respective handler.
- The structure "load → check → act → save" remains part of the use-case code.
