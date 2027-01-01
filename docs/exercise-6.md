# Exercise 6: Project Continuation and Aspect Oriented Programming (AOP)

Group 10 · SQR (AI Travel Companion)

---

## Task 1: Backend continuation

The Journey Management context currently implements Create Journey, Add Companion and Remove Companion as vertical slices through domain, application, infrastructure and HTTP. The domain events are [`JourneyCreated`](../backend/src/sqr/journey_management/domain/journey/events/journey_created.py), [`CompanionAdded`](../backend/src/sqr/journey_management/domain/journey/events/companion_added.py) and [`CompanionRemoved`](../backend/src/sqr/journey_management/domain/journey/events/companion_removed.py); the aggregate records them in [`journey.py`](../backend/src/sqr/journey_management/domain/journey/journey.py).

Event handling is implemented: `Journey.pull_events()` returns and clears the recorded events, the repository stores aggregate state without events, and successful command handlers publish their events through the `EventPublisher` port. The HTTP routes currently cover Create Journey and Get Journey; Add Companion and Remove Companion exist as command handlers and are not yet exposed through HTTP.

## Task 2: Frontend continuation

The frontend setup (Vue, Vuetify, Vite, API proxy) already existed. On top of it we built the first user-facing feature: creating a journey. It runs through the whole stack, from the form in the browser to the existing Create Journey use case.

**Implemented**

- **Home page:** [`HomeView.vue`](../frontend/src/views/HomeView.vue) replaces the demo content of the Vue template and links to the form.
- **Create journey form:** [`CreateJourneyView.vue`](../frontend/src/views/journey_management/CreateJourneyView.vue) is available at `/journeys/new` and has fields for title, start date and end date.
- **HTTP route:** `POST /api/journey_management/create_journey` returns 201 with the created journey, or 422 with a reason if the title or timeframe is invalid (PR #21).
- **Connecting both:** The form sends its data to the route and shows either a success message or an error. It distinguishes between a journey rejected by the domain, incomplete data and an unreachable backend (PR #22).

We also removed template styles that restricted the layout and overrode Vuetify, and enabled polling in the Vite dev server, because Docker on Windows does not forward file changes into the container.

**Validation stays in the backend**

The form does not check titles or dates itself. These rules already exist in `Journey.create()`, and the backend has to enforce them anyway because requests can bypass the browser. Repeating them in the frontend would mean maintaining them twice. The disadvantage is that the user only sees one error at a time, and only after submitting.

**Tests**

We worked test-first with separate red and green commits. The component tests use Vitest and Vue Test Utils and replace `fetch` with a stub, so they run without a backend. They cover the form fields, the navigation, the request that is sent and all four outcomes (success, rejected, incomplete, unreachable). The route has its own backend tests.

**Current limitations**

- There is no login yet. The form sends no user identity, so the backend assigns created journeys to a placeholder user.
- Created journeys cannot be viewed in the frontend yet. A journey detail view is our next step.

**LLM usage**

This was our first feature built with Vue. The LLM explained the concepts and recommended validating in both the frontend and the backend. We decided against that to avoid duplicating the domain rules.

## Task 3: Aspect Oriented Programming (AOP)

### 3.1 Core concepts and transfer to Python

- **Cross-cutting concerns** affect several use cases or modules and otherwise end up tangled with business logic in each of them (for example logging, security or transactions).
- **Join points** are the points in the program where an aspect can intervene; in our object-oriented code these are method executions. **Pointcuts** select the join points to advise.
- **Advice** is the code executed at a join point. Before advice runs before the method, after advice after it, and around advice wraps the call and can control its execution.
- **Weaving** inserts the advice into the program. AspectJ weaves at compile or load time, Spring uses proxies managed by the container.

Transferring this to Python is less direct: there is no pointcut language or aspect container, and decorators are ordinary functions. We used a decorator as an annotation-like marker (`@publishes_events`) directly on the command handler's `execute` method: the decorated method is the join point, the decorator placement is the pointcut, and the wrapper is around advice (call the original, pull events after success, publish them, return the result). Pointcut and join point coincide only because the decorator is placed explicitly at each target method; a forgotten decorator leaves a handler unadvised. Preserving the method signature for the type checker is also more involved than in Java (we used `ParamSpec`, protocols and casts). Weaving happens at class definition when the module is imported; no proxy or container is involved. Constructor injection supplies the publisher: the decorator reads it from `self.publisher`, so tests can pass a `FakePublisher` and the application wires the real bus.

### 3.2 Project-specific AOP analysis

Our command handlers repeat the same skeleton: load the aggregate, check authority, perform the change, save. Two parts of that are candidates for aspects: authorization and event handling.

Authorization looks cross-cutting at first because every command checks the acting user. The rules differ per command and depend on the loaded aggregate (`Journey.owner`, `journey.companions`), so a generic aspect would either load the journey a second time or only check a generic "user present" condition. We recorded the rejection in [ADR 0006](adr/0006-authorization-not-an-aspect.md) and kept the checks explicit in the handlers.

Logging is the classic textbook example and uniform, but it gave us little product value, so we did not choose it. Future LLM interaction would also contain repeating functionality (retries, logging, token accounting), but the AI Assistance context is not implemented yet.

We chose event handling: pulling and publishing domain events after a successful command is identical for every command handler and does not depend on use-case-specific rules. The aggregate already recorded events, but nothing drained or published them, so the repository snapshots carried old events along. An aspect closes this gap and prepares the later cross-context integration.

### 3.3 AOP integration

The aspect is `@publishes_events` in [`application/aspects/publishes_events.py`](../backend/src/sqr/journey_management/application/aspects/publishes_events.py). The application layer defines the `EventPublisher` port in [`application/ports.py`](../backend/src/sqr/journey_management/application/ports.py); the infrastructure implements it as [`InMemoryEventBus`](../backend/src/sqr/journey_management/infrastructure/events/in_memory/event_bus.py) with `subscribe(event_type, listener)` and `publish(event)` (synchronous, per event type, subscriber exceptions are logged and do not fail the command). The decorator is applied to `execute` of the three command handlers. `create_app()` creates the bus in `app.state.event_bus`, and `dependencies.py` passes it to the handlers. The decision is recorded in [ADR 0007](adr/0007-domain-events-as-aspect.md); the work is in PR #24, and the later move of port and bus to a shared location is tracked in issue #23.

### LLM usage in this exercise

I used an LLM first to discuss the AOP concepts and how the Java examples from the lecture map to Python. I then analyzed the cross-cutting concerns in the project myself. The original plan was to implement authorization as an aspect to have a non-generic AOP example (unlike logging which would have been too generic to learn). During planning with the LLM, a problem appeared: each command has different authorization rules and they depend on the loaded journey state. Noticeably, the LLM never advised against authorization as an aspect and repeatedly argued why it could still work; I finally rejected it and switched to event handling. The planning for event handling was again done with the LLM, and the implementation was written agentically.
