# Exercise 5: Software and Architecture Metrics for Code Quality and Architecture Optimization

Group 10 · SQR (AI Travel Companion)

**Measured state:** `main` at commit `2bbbf92` (merge of PR #15), measured on 16 and 17 December 2026. **Scope:** production code in `backend/src` (14 files). The tests in `backend/tests` (7 files) are included only where it is stated.

All raw results and the Emerge configuration are in [`docs/metrics/`](metrics/).

---

## Tools Used

| Purpose | Tool (version) | Used in | Run by |
|---|---|---|---|
| Size, complexity, duplication, technical debt, quality rating | **SonarQube** Community Build (local Docker container) with `sonar-scanner-cli` | Task 1, 3 | me |
| Coupling (fan-in, fan-out), dependency graph, cluster detection | **Emerge** 2.0.7 ([config](metrics/emerge.yaml)) | Task 1 | me |
| Lines of code, cyclomatic complexity (CC), maintainability index (MI) | `radon` 6.0.1 | Task 1 | LLM |
| Lines, CC and parameters per method | `lizard` 1.26.1 | Task 1 | LLM |
| Layer rule check | `import-linter` 2.17 (only to verify, not added to the project) | Task 1 | LLM |
| Test and branch coverage | `coverage.py` 7.17.3 via `pytest-cov` 7.1.0 (`./dev test`) | Task 2 | me and the CI |
| Further rule violations, formatting | `ruff` 0.17.6 (extended rule set), `ruff format --check` | Task 3 | LLM |
| Duplicate code | `pylint` 4.2.0 (`duplicate-code`) | Task 3 | LLM |
| Dead code | `vulture` 2.16 | Task 3 | LLM |
| Type debt | `mypy` 2.4.1 with `--strict` | Task 3 | LLM |
| Vulnerable and outdated dependencies | `pip-audit` 2.10.1, `uv pip list --outdated` | Task 3 | LLM |

"LLM" means that the LLM ran the tool in its own environment on a checkout of the same commit and gave me the output, which I then reviewed. The commands are in the appendix, so anyone can repeat them.

**How I used the LLM:** I worked with an LLM (Claude, Anthropic) throughout this exercise. It chose Python tools for the Java tools of the worksheet (JaCoCo → `coverage.py`, IntelliJ Metrics → `radon` and `lizard`) and ran the smaller command-line tools, helped me set up SonarQube and Emerge in Docker (and debug two Emerge problems, see the appendix), interpret the results against our ADRs, and find debt the tools did not report. The individual uses are documented in the "LLM usage" parts of Task 1 and Task 3.

---

## Task 1: Simple Metrics and Coupling

### 1.1 Simple Metrics

![SonarQube summary of SQR](metrics/sonar-summary.png)
_Figure 1: SonarQube summary (overall code)_

The tools count slightly differently, so I list them side by side:

| Metric | SonarQube | radon / lizard / coverage.py | Note |
|---|---|---|---|
| Files | 14 | 14 | |
| Lines (all lines) | 433 | 421 (radon `LOC`) | Different counting of blank lines at the end of files |
| Lines of code (without blank lines and comments) | 267 | 269 (radon `SLOC`, lizard `NLOC`) | Small differences with multi-line docstrings |
| Statements | 187 | 198 (coverage.py) | coverage.py also counts `class` and `def` lines as executable |
| Classes | 23 | 23 | |
| Functions / methods | 22 | 22 | |
| Comment lines | 67 (20.1 %) | 7 % of all lines (radon `C + M % L`) | SonarQube counts docstrings as comments and divides by code + comment lines; radon divides by all lines |
| Cyclomatic complexity (sum) | 35 | 38 (radon and lizard) | Different counting rules, e.g. for generator expressions with `if` |
| Cognitive complexity (sum) | 11 | – | Only SonarQube measures it |
| Ø lines per method | – | 6.4 (lizard) | |
| Ø parameters per method (without `self`/`cls`) | – | 1.27 (lizard) | |
| Ø cyclomatic complexity per method | – | 1.7 (lizard) | |

**Terms:**
- **Cyclomatic complexity** counts the possible paths through a method: every `if`, loop and `and`/`or` adds 1. It is the minimum number of tests needed to take every path once.
- **Cognitive complexity** measures how hard code is to read for a human. Nested conditions count more than conditions one after another. 11 for the whole project means there is hardly any nested logic.

For the tests, radon counts 791 lines and 604 lines of code in 46 test functions (47 test runs, one is parametrized). The tests are therefore 2.25 times as large as the production code.

**Largest and most complex methods** (lizard; all others are smaller):

| Method | Lines | CC | Parameters |
|---|---|---|---|
| `Journey.create` | 30 | 4 | 5 |
| `Journey.share_journey` | 23 | 3 | 4 |
| `Journey.remove_companion` | 17 | 5 | 2 |
| `RemoveCompanionHandler.execute` | 13 | 2 | 2 |
| `AddCompanionHandler.execute` | 12 | 2 | 2 |

![Emerge dependency graph, node size by lines of code](metrics/emerge-sloc.png)
_Figure 2: Emerge, lines of code per file (larger node = more code)_

**Per file:** `journey.py` holds 108 of the 269 lines of code (40 %) and has the lowest maintainability index (radon MI 58.0, rank A). It contains the class `Journey` with 7 methods, the only class with more than 3 methods. All 14 files reach rank A in radon, and no method has a CC above 5.

**Interpretation:** At 267–269 lines the code base is small, and all values are low. I see them as a baseline for the coming phases, not as warning signs. The one hot spot is the aggregate root `Journey`: it holds all domain logic of the context, which is what an aggregate root is supposed to do.

### 1.2 Coupling Metrics

**Terms** (counted per file, only imports inside `sqr`; standard-library imports are excluded in the Emerge config):
- **Fan-in (afferent coupling, Ca):** how many other files import this file. High fan-in = many depend on it, so a change here has a wide effect.
- **Fan-out (efferent coupling, Ce):** how many other files this file imports. High fan-out = it depends on many others and breaks easily.
- **Instability** `I = Ce / (Ca + Ce)`: 0 = stable, 1 = unstable (Robert C. Martin). Emerge does not compute it; I calculated it from Emerge's fan-in and fan-out.
- **Louvain modularity:** Emerge groups files that import each other often into "communities" and rates from −0.5 to 1 how clearly they are separated.

![Emerge dependency graph](metrics/emerge-graph.png)
_Figure 3: Emerge dependency graph. Each node is a file, each line an import; the colors are the Louvain communities._

**Per file** (Emerge):

| File | Fan-in | Fan-out | I |
|---|---|---|---|
| `domain/journey/journey.py` | 6 | 6 | 0.50 |
| `domain/repositories.py` | 5 | 1 | 0.17 |
| `domain/journey/events/domain_event.py` | 4 | 0 | 0.00 |
| `domain/exceptions.py` | 2 | 0 | 0.00 |
| `application/errors.py` | 2 | 0 | 0.00 |
| `domain/journey/journey_companion.py` | 1 | 0 | 0.00 |
| the three event files | 1 | 1 | 0.50 |
| `application/commands/add_companion.py`, `remove_companion.py` | 0 | 3 | 1.00 |
| `application/commands/create_journey.py`, `queries/get_journey.py` | 0 | 2 | 1.00 |
| `infrastructure/.../journey_repository.py` | 0 | 3 | 1.00 |
| **Average** | **1.64** | **1.64** | |

![Emerge fan-in heatmap](metrics/emerge-fan-in.png)
_Figure 4: Emerge heatmap for fan-in. `journey.py` glows strongest._

![Emerge fan-out heatmap](metrics/emerge-fan-out.png)
_Figure 5: Emerge heatmap for fan-out. Again `journey.py` stands out, since it has the highest value in both metrics (6)._

**Per layer** (I counted the imports between layers in Emerge's dependency graph):

| Layer | Files | Imports from other layers (Ce) | Files of other layers that import it (Ca) | I |
|---|---|---|---|---|
| `domain` | 8 | 0 | 5 | 0.00 |
| `application` | 5 | 2 files (`journey.py`, `repositories.py`) | 0 | 1.00 |
| `infrastructure` | 1 | 3 files | 0 | 1.00 |

There are 8 imports from `application` to `domain` and 3 from `infrastructure` to `domain`. There are no imports in the other direction and no cycles. The LLM verified this rule once with `import-linter` (a `layers` contract infrastructure → application → domain): 1 contract kept, 0 broken.

**Louvain communities** (Emerge, see the colors in Figure 3 and the overall metrics in Figure 6): 5 communities with modularity 0.17. They do not follow our layers but the imports: the events with `DomainEvent` (4 files), `Journey` with `JourneyCompanion` (2), the two companion handlers with `NotPermitted` (3), `create_journey` and `get_journey` with the repository port (3), and the in-memory repository with the domain exceptions (2). The low modularity means that the groups are not clearly separated, because almost everything is connected through `journey.py`. With 14 files in one bounded context that is expected.

![Emerge overall metrics](metrics/emerge-overall.png)

_Figure 6: Emerge overall metrics_

**Interpretation:**
- The dependency rule of clean architecture holds for the whole code base. This is the most important architectural result.
- `application` and `infrastructure` have `I = 1`, because nothing depends on them yet (there is no interface layer). That will change with the API.
- `domain` is maximally stable (`I = 0`), as DDD intends: the core does not depend on anything outward.
- `journey.py` is both the most depended-on and the most dependent file (fan-in and fan-out 6). All its dependencies stay inside its own context (events, exceptions, companion).

**Remark on Emerge:** Emerge counts lines and methods per file a bit differently from the other tools (325 lines including docstrings, 20 methods instead of 22, presumably without properties). For size I therefore use SonarQube, radon and lizard, and Emerge only for coupling and the graphics.

### 1.3 LLM Usage: Optimization Suggestions

I gave the LLM the tool results of 1.1 and 1.2 together with the code and our ADRs and asked which places the metrics point to and how they could be simplified or modularized. The table lists its suggestions and my assessment. Whether we implement a suggestion we decide in the team (see Task 3 for the order).

| # | Observation (metric) | LLM suggestion | My assessment |
|---|---|---|---|
| 1 | `Journey.create` has the most parameters (5) and the most lines (30) | Group `start_date` and `end_date` into a `Timeframe` value object; the rule "start before end" moves there | **Later**, together with the "Change Timeframe" slice (Phase 2), where the value object is needed a second time |
| 2 | Same method, 30 lines | Split the validation into helper methods or a rule list | **No:** [ADR 0002](adr/0002-domain-validation-if-chain.md) keeps the explicit `if` chain, and CC 4 does not justify a change |
| 3 | `share_journey` has 4 parameters, two of them free `str` (`role`, `permission`) | Replace the strings with enums `Role` and `Permission` | **Yes**, see TD-1 and TD-2 in Task 3 |
| 4 | `journey.py`: fan-in and fan-out 6 | No change now. Record the value at the end of every phase as an early warning; the seven planned Phase 2 slices will probably add events and exceptions. If it grows strongly, check the aggregate boundaries in an event storming or ADR | **Watch** |
| 5 | The dependency direction is correct but only protected by convention | Enforce it with an `import-linter` contract in `./dev lint` | **Team decision:** a new dev dependency, ideally with a short ADR (as for mypy in [ADR 0004](adr/0004-typechecker-and-testing.md)) |
| 6 | `journey.py` holds 40 % of the code | Split the file | **No:** one aggregate stays in one file; splitting would only add imports and thus coupling |

---

## Task 2: Test Coverage (already at 100 %)

The worksheet asks to raise the coverage to about 80 %. Our coverage is already **100 % statement and branch coverage**, and the build enforces it. So there was nothing to raise, and I did not write new tests in this exercise. Ideas for tests and edge cases from the LLM were already part of [Exercise 4](exercise-4.md) (Task 2). SonarQube confirms the value (Figure 1: 100 % on 198 lines to cover), because it imports our `coverage.xml`.

**Current state** (`./dev test`, `coverage.py` 7.17.3):

| Value | Result |
|---|---|
| Files measured (`backend/src`) | 14, each at 100.0 % |
| Statements | 198, 0 missed |
| Branches | 18, 0 partially covered |
| Test runs | 47 passed (46 test functions, one parametrized) |
| Type check (`mypy`, standard mode) | no issues in 21 files |

**What 100 % does and does not say:** The metric shows that every line and branch was executed by some test, not that every behavior is checked. Task 3 shows the difference: the gap TD-1 (a second owner can be added) exists although coverage is 100 %.

---

## Task 3: Technical Debt and Rule Violations

### 3.1 SonarQube Result

![SonarQube maintainability measures](metrics/sonar-maintainability.png)

_Figure 7: SonarQube maintainability measures_


With the default rule set ("Sonar way") SonarQube reports **no technical debt at all**, so the maintainability bubble chart stays empty (it draws one bubble per file, sized by the number of issues). This does not mean the code is free of debt. SonarQube only knows general rules; it cannot see whether our code keeps our own domain rules, and it does not check formatting conventions. I therefore extended the analysis.

### 3.2 Further Tools and LLM Analysis

**Approach:** The LLM ran further tools on `main` (ruff with an extended rule set, `ruff format --check`, `mypy --strict`, pylint, vulture, pip-audit). Then I discussed their output and my SonarQube result with the LLM and asked it to read the code against the invariants written in the docstrings and to suggest how to reduce each debt. Every finding below is backed by a measurement or a reproduction. I rated each finding by **severity** (High: can produce wrong behavior; Medium: makes change harder or hides future bugs; Low: hygiene) and by **effort** (S: one small commit; M: one PR with tests; L: needs a design decision or ADR). SonarQube's minutes estimate is not available for these findings, since SonarQube did not report them.

### Technical Debt Register

| ID | Category | Finding and evidence | Severity | Effort | Reduction |
|---|---|---|---|---|---|
| TD-1 | Design / correctness | **The owner invariant can be broken.** `Journey.owner` states "exactly one exists", but `AddCompanion` passes `role` and `permission` as free text to `share_journey`. Reproduced with a script: `AddCompanion(role="OWNER")` produces a journey with two owners, and the second one cannot be removed (`OwnerCannotBeRemoved`); `role="banana"`, `permission="xyz"` are accepted as well. Neither SonarQube nor the other tools reported this, and coverage is 100 %. | High | M | Introduce `Role` and `Permission` as enums in the domain. `share_journey` rejects `OWNER` with a domain error. Write the test first (red: "cannot add a second owner"), then fix. |
| TD-2 | Duplication | The role strings are duplicated: `"OWNER"` 3× in `journey.py`; the defaults `"COMPANION"` and `"read"` are defined twice (`AddCompanion` and `Journey.share_journey`); `"write"` 1×. Too short for SonarQube's or pylint's duplicate detection. | Medium | S | Fixed by the enums of TD-1 (one source of truth, defaults only in the domain). |
| TD-3 | Tooling | **Formatting is not enforced by the CI.** `ruff format --check` reports 8 files (4 in `src`, 4 in `tests`). The lint workflow only runs `ruff check`, and line length (E501) is not a selected rule (4 long lines in `src`). Our convention "run `./dev format` before every commit" is therefore not checked. | Medium | S | Run `./dev format` once and add `./dev format --check` to the lint job (same job name, so the required check stays valid). |
| TD-4 | Test code | Test fixtures are copied: the constant `NOW` is defined in 6 test files, the same `OWNER_ID` and `COMPANION_ID` UUIDs in 2, there are 2 different `_arrange` helpers, and `Journey.create(...)` is called 33 times, often with identical arguments. The repeated parts are only a few lines long, so no tool reports them as duplicates. | Medium | M | Create a `conftest.py` with shared fixtures or a small builder for a journey. |
| TD-5 | Typing | `mypy --strict` reports 0 errors in `src` (14 files) but 62 in `tests` (missing `-> None` on test functions, untyped `_arrange`). ADR 0004 deliberately uses standard mode. | Low | S | Enable strict mode for `src` only (per-module override) and annotate tests step by step. This extends ADR 0004. |
| TD-6 | Design | Known since the code review in [Exercise 4](exercise-4.md): the constructor of `Journey` can be called directly and skips the rules of `create`; `Journey.events` is a public list that is never drained after saving. | Medium | L | Decide together with the persistence design (Phase 4: loading a journey from the database needs a constructor) and with [Issue #9](https://github.com/LukeMitDemHut/moderne-softwareentwicklung/issues/9) (event publishing); record the decision as an ADR. |
| TD-7 | Dependencies | `pip-audit` finds **no known vulnerabilities** in the 15 locked packages. Three are slightly outdated: `coverage` 7.17.3 → 7.18.0, `packaging` 26.3 → 26.4, `ruff` 0.17.6 → 0.17.7. The `Dockerfile` copies `uv` from the floating tag `uv:latest`, so builds are not reproducible. | Low | S | `uv lock --upgrade` from time to time; pin the `uv` image to a version. |
| TD-8 | Documentation | [ADR 0003](adr/0003-repository-miss-raises-domain-error.md) names the exception `JourneyNotFoundError`, the code uses `JourneyNotFound`. `CI-CD-PLAN.md` still says a coverage threshold is "a later addition", but `fail_under = 100` is enforced. `./dev --help` prints only a TODO. | Low | S | Align the texts with the code (docs only). |

```mermaid
quadrantChart
    title Technical debt: severity vs. effort
    x-axis Low effort --> High effort
    y-axis Low severity --> High severity
    quadrant-1 Plan carefully
    quadrant-2 Fix first
    quadrant-3 Fix along the way
    quadrant-4 Reconsider
    TD-1: [0.5, 0.9]
    TD-2: [0.2, 0.55]
    TD-3: [0.25, 0.6]
    TD-4: [0.55, 0.5]
    TD-5: [0.2, 0.2]
    TD-6: [0.85, 0.6]
    TD-7: [0.15, 0.15]
    TD-8: [0.1, 0.25]
```
_Figure 8: The debt register as a matrix, created by the LLM from the register above (S/M/L and Low/Medium/High mapped onto the axes; within a group the points are only spread for readability)_

**Order of reduction (proposal):** 1. TD-1 and TD-2 in one PR with TDD (the only finding that can cause wrong behavior). 2. TD-3 together with the one-time `./dev format`, in the same PR as a code change. 3. TD-4, TD-5, TD-7 and TD-8 as small follow-ups. 4. TD-6 as a team decision with an ADR.

### Checked without Findings or Not Counted as Debt

- **Duplicate code:** SonarQube 0.0 %; `pylint` `duplicate-code` finds nothing in `src` (blocks of 4 or more lines) or `tests` (6 or more lines). The three command handlers share the same structure (load, check authority, change, save). I consider this an intended use-case template, not duplication.
- **Complexity:** no method above CC 5, cognitive complexity 11 in total, no import cycles (Task 1).
- **Dead code:** `vulture` reports 13 candidates at 60 % confidence in `src` alone (handlers, `occurred_at`, `Journey.companions`, the in-memory repository). All of them are used by the tests, and a run over `src` and `tests` together reports 0. They only wait for the interface layer.
- **Naming of exceptions:** `ruff` rule N818 (7 exceptions without the suffix `Error`). The missing suffix is our convention (`JourneyNotFound` next to `InvalidJourneyTitle`), so I accept it.
- **Further `ruff` findings:** `--select ALL` gives 104 findings on `src`, mostly docstring rules (D), copyright headers (CPY001), missing `__init__.py` (INP001) and exception message style (TRY003, EM10x). These are conventions we have not adopted. `pylint` also reports "too few public methods" for the handlers and `DomainEvent`, which is normal for use-case and marker classes.
- **Open `TODO` markers:** 3 (two in `compose.yaml` for server and frontend, one in the `dev` help text). They describe planned work.

### LLM Usage in This Task

The tools found the hygiene items (TD-3, TD-5, TD-7). The most important finding, TD-1, came from the LLM: when I asked it to read the code against the invariants in the docstrings, it pointed out that `role` is passed through unchecked. It then reproduced it with a short throwaway script, which I checked. Neither SonarQube nor our 100 % coverage had shown it. In turn I had to check the LLM's interpretation of some tool output: the `vulture` candidates had to be compared with the tests before they could be dismissed. The categorization, the severity ratings and the order of reduction were suggested by the LLM; I reviewed and adjusted them.

---

## Task 5: Reflection on Metrics and the LLM

The metrics mainly confirmed what our architecture is designed for. Complexity is low (cognitive complexity 11 for the whole project), all dependencies point towards the domain without a cycle, and SonarQube rates the code with A and zero technical debt. With 267 lines of production code this is not surprising, and some values say little at this size: Emerge's low modularity of 0.17 only reflects that everything in one bounded context is connected through `journey.py`. I therefore see the numbers as a baseline for the next phases, not as targets.

The most valuable finding did not come from a metric. SonarQube, the other tools and 100 % branch coverage were all silent about the fact that `AddCompanion` can create a second owner. It surfaced when the LLM compared the code with the invariants in our docstrings. This changed how I read "zero debt" and "100 % coverage": both say that the code follows general rules and that every line ran, not that our domain rules hold.

The LLM helped me most in three places. First, it found Python tools for the Java tools of the worksheet and helped me run SonarQube and Emerge in Docker, including two problems with Emerge that I would have struggled to solve alone. Second, it interpreted the results against our ADRs; for example, it did not push the rule-list refactoring that ADR 0002 rejected. Third, it found design debt that no tool can see. Its limits were clear as well: some tool output needed checking before it could be trusted, and its suggestions remain proposals that we decide on as a team. Next time I would record the metrics at the end of each phase, so trends become visible.

