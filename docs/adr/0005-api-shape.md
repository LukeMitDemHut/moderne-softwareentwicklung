# 0005: HTTP API shape — RPC-style paths and the query's read-model boundary

## Status

**Status:** Accepted · **Date:** 2026-12-16

## Context

The first bounded-context query reaches HTTP: retrieving a journey by ID through the `journey_management` context's interfaces layer.

Two questions needed a decision:

1. **Path vocabulary.** Should URLs follow REST conventions (`/journeys/{id}`) or use the names of the use cases handled by the context?
2. **Response boundary.** The handler returns the entire journey aggregate, but the implementation plan states that domain objects must not leak beyond the domain layer. We therefore need to define which data the HTTP response contains and which data it excludes.

Route ownership is already established: the composition root owns the `/api` prefix, and each context defines its own routes below it.

The error response format is out of scope. It will be addressed with the exception-mapping step.

## Decision

### RPC-style paths

Paths use the names of the use cases defined by each context. For example:

`/api/journey_management/get_journey/{id}`

This keeps the HTTP contract aligned with the language already used by handlers and tests. The convention applies consistently across all contexts.

Only the path naming follows the RPC style. HTTP method semantics remain unchanged:

- GET remains idempotent and cacheable.
- Requests using an unsupported method return 405.
- Unknown paths return 404.

These behaviours are covered by the route contract tests introduced in the `/health` step.

### Explicit read-model boundary

The response contains:

- `id`
- `title`
- `start_date`
- `end_date`
- The owner's `user_id`
- `companions`, each containing `user_id`, `role` and `permission`

The response is a read model, not a serialized domain aggregate. The distinction between the included fields is based on their ownership:

- **Context-local data is serialized fully.** `role` and `permission` belong to the journey context. They are data, not references to another context, so no additional lookup is needed.
- **Cross-context references remain IDs.** `user_id` refers to a user managed by a User Management context that does not exist yet. Resolving these references would require access to another context's model. Identity-only references allow contexts to share facts without sharing models.
- **Events are excluded.** They describe internal changes to the aggregate, not its current state. Including them would also tie the API contract to every new event type.

### Why companions are included

YAGNI applies to mechanisms such as logic, caching and dependencies. It does not mean withholding data that the handler already provides.

Companions are local data and require no additional processing. The most likely consumer of this endpoint is a journey detail view that displays companions. The corresponding add and remove use cases already exist.

Including companions therefore avoids introducing another request for data that is already available and has a concrete use.

One assumption is that all companions can currently be shown to every user. This is deliberate and short-lived: authorization will quickly follow — at first as a stub acting user rather than real authentication — and will then decide what a response may reveal to whom.

### Scope of the read model

The read-model boundary currently sits at the context level (`/journey_management`), not around individual use cases. There is one query endpoint serving the context.

If journey management grows, additional query endpoints can provide responses for specific use cases. Examples include listing journeys, retrieving different detail views or fetching companions separately.

This allows each endpoint to return the data needed for its use case instead of continually expanding a single response.

## Consequences

- (+) The API contract uses the same terminology as handlers and tests. The path-naming convention is established once per context rather than decided separately for each endpoint.
- (+) Cross-context references remain independent of other contexts' internal models.
- (−) Verb-based paths give up the uniform resource conventions supported by some tooling and clients.
- (−) Companion structure becomes part of the published contract. With a single internal client, changes require updates on both sides but remain straightforward.
- The two contract tests cover successful retrieval and an unknown journey ID returning 404. The coverage gate makes the error path mandatory as soon as exception mapping exists.

## Alternatives considered

- **REST resource paths** (`/api/journeys/{id}`): Provide familiar conventions and broad tooling support. Rejected because the paths would use different terminology from the use cases. Operations such as `share_journey` and `remove_companion` would also fit less naturally into a resource-based structure.

- **Minimal response:** Return only scalar fields and add companions later. Rejected because companions are already available, have a concrete use in the expected client view and require no additional processing. YAGNI applies to mechanisms, not to existing data with an identifiable consumer.

- **Hydrated references:** Resolve user IDs into user details. Not possible today because the User Management context does not exist yet. It would also introduce a dependency between contexts.

- **Full aggregate serialization:** Return everything held by the aggregate, including domain events. Rejected because internal domain structures and change history are not part of the HTTP contract.

## References

- Layer structure and the rule against exposing domain objects: `docs/implementation_plan.md`
- Context boundaries and route ownership: ADR 0001
- Test and type gates: ADR 0004
- Working mode and understanding-before-progress rule: `AGENTS.md`
- Route contract conventions (405 and 404 for unknown paths): `/health` implementation step