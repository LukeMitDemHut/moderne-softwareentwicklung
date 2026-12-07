# 0001: `backend/` is the Python project root and the container boundary

## Status

Accepted (2026-11-20)

## Context

The repository holds (or will hold) several worlds: Python backend code, a Vue.js
frontend, docs, and CI/deployment tooling. When the containerized dev environment was
introduced, the question was where the *container's* world begins and how Python
packaging fits into a multi-part repository.

Two constraints drove the design:

1. **The dev container should contain only the project** — docs, the `./dev`
   script, compose files and other tooling must not ride into the image or the bind
   mount, even though nothing would read them there.
2. **Python packaging rules must hold.** A `pyproject.toml` may sit at a *project*
   root, never inside a package. pytest resolves `rootdir` by walking up from the test
   directory, and `pythonpath`/`testpaths` resolve relative to that manifest — so the
   manifest's location defines the project.

## Decision

- `backend/` is a sub-project root. It contains `pyproject.toml`, `uv.lock`,
  `Dockerfile`, `src/` and `tests/`.
- The repository root keeps the workspace artifacts: `dev`, `compose.yaml`,
  `Dockerfile`-orchestration, `docs/`, CI workflows and — later — `frontend/` as a
  sibling sub-project with its own toolchain and manifest.
- The container boundary is *structural*: the app service bind-mounts `./backend:/app`
  and builds from `context: ./backend`. Docs and tooling are siblings of `backend/` and
  physically cannot enter the container.
- The dependency directory is kept outside the mounted tree via
  `UV_PROJECT_ENVIRONMENT=/opt/venv` (compare PHP's `vendor/` living inside the project).
- If a second Python project appears (e.g. tooling that outgrows `backend/`), the sub
  project is promoted to a sibling — the manifest is not welded to the repository root.

## Consequences

- One mount line (`./backend:/app`) and it can never drift, because the boundary is
  expressed in directory layout, not in a filter list.
- Tooling files cannot leak into the container and cannot be edited accidentally there.
- `frontend/` gets the same structural treatment later: own directory, own manifest,
  own service container instead of a shared mount.
- All backend commands are backend-relative; `./dev` and CI absorb the one directory
  step.
- Several paths in CI, docs and the plan tree shifted one level — documented in the same
  PR that introduced the layout, not silently.
- Moving the whole project deeper (or into an uv workspace) later is a mechanical move:
  manifest, `src/`, `tests/` and the Dockerfile relocate together in one commit.

## Alternatives considered

- **Backend as repository root** (original plan: `pyproject.toml`, `src/`, `tests/` at
  root, frontend joins later as a sibling). Valid and simpler for a single project, but
  docs/tooling then sit "inside" the Python project, and the container must be kept
  clean by mount discipline instead of by structure.
- **Precise mounts instead of a directory boundary** (bind `pyproject.toml`,
  `src/`, `tests/` as three separate lines). Achieves the same for pytest, but every
  tool discovery change becomes a new mount line; drifts silently.
- **Manifest inside the package** (the first attempt). Not a recognized layout; broken
  test collection proved it before review even finished.

## References

- Tooling PR ("chore: prepare repo structure for docker tooling", `f380a47`)
  and the structure review discussion that produced this decision
- Tree and path documentation: `docs/implementation_plan.md` (repository structure)
- Runtime contract: `docs/CI-CD-PLAN.md` §4 (`./dev` contract) and §6
