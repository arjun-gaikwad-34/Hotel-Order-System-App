# Track 2 — Code Quality, Correctness & Maintainability Blueprint

## Hotel Order System — Enterprise Quality Standards Reference

| Attribute        | Value                                          |
|------------------|------------------------------------------------|
| **Track**        | 2 — Quality & Maintainability                  |
| **Status**       | Draft                                          |
| **Audience**     | Backend, Frontend, Tech Leads, Architects      |
| **Depends On**   | Track 0 (baseline), Track 1 (architecture)     |
| **Date**         | February 2026                                  |

---

# 1. Executive Summary

Track 1 established the **architectural skeleton**—layered backend, componentized frontend, cross-cutting concerns. However, architecture alone does not prevent regression. Code-level risks remain pervasive in the current Hotel Order System codebase:

- `main.py` still contains all business logic, database access, and routing in a single file (~75 lines, zero separation of concerns).
- Placeholder files across `order_service.py`, `order_repository.py`, `order_dto.py`, and `order.py` (domain model) contain no implementation—only comments.
- The integration test (`test_orders_endpoint.py`) imports directly from the monolith and has no test isolation.
- The unit test (`test_order_service.py`) references an `OrderService` class that does not yet exist.
- The frontend `App.js` is a single 109-line God Component handling guest, staff, and admin flows.
- The legacy `frontend/api.js` hardcodes `http://localhost:8000` while the new `src/services/api.js` uses Axios with env vars—two competing API layers.
- No linting, no formatting config, no type annotations beyond Pydantic base models, and no deterministic test data strategy.

**Track 2 closes these gaps.** It defines the engineering discipline—standards, strategies, playbooks, and quality gates—that transforms "working code" into enterprise-grade, maintainable software. Every standard in this document exists to:

1. **Prevent regression** into Track 0 behaviors.
2. **Enable safe, confident refactoring** as the team fills in placeholder implementations.
3. **Scale to large teams** (10+ developers) and 100k+ users without quality erosion.
4. **Establish a shared quality language** across the organization.

> **Constraint reminder:** This track defines *standards and strategies only*—no source code, no CI/CD configs, no tooling installation commands.

---

# 2. Formatting & Linting Standards

## 2.1 Formatting Philosophy

**Opinionated formatting is non-negotiable.** Formatting debates waste engineering hours. The team adopts a single, deterministic formatter per language and never overrides its defaults.

| Principle | Rationale |
|-----------|-----------|
| Zero-config formatting | Eliminates bikeshedding; every file looks identical regardless of author |
| Format-on-save | Developers never think about formatting; it is automatic |
| Formatter is authoritative | If the formatter changes output, the new output is correct by definition |
| No per-file exceptions | Consistency across the entire codebase, no `.prettier-ignore` or `# fmt: off` blocks unless absolutely required for generated code |

## 2.2 Python (Backend) — Formatting & Linting

### Formatting Responsibilities

| Concern | Tool Role | Notes |
|---------|-----------|-------|
| Code formatting (whitespace, line length, quotes) | Black (or Ruff format) | Line length: 88 chars. Single formatter, zero config. |
| Import sorting | isort (or Ruff isort) | Profile: `black`. Force single-line imports for clarity. |
| Docstring formatting | pydocstyle (D200-series) | Google-style docstrings for all public functions |

### Linting Responsibilities

| Concern | Tool Role | Severity |
|---------|-----------|----------|
| Code style & correctness | Ruff (replaces flake8, pylint subset) | Error — blocks merge |
| Security patterns | Bandit (via Ruff S-rules) | Error — blocks merge |
| Complexity checks | Ruff C901 (McCabe) | Warning at 10, Error at 15 |
| Dead code detection | Ruff F841 (unused variables), vulture | Warning |
| Type correctness | mypy / pyright (see Section 3) | Error — blocks merge |

### Import Ordering Rules (Python)

Imports must follow this strict order, separated by blank lines:

```
1. Standard library imports         (os, sys, typing, datetime)
2. Third-party imports              (fastapi, pydantic, sqlalchemy)
3. Local application imports        (backend.core, backend.domain)
   3a. Core / infrastructure        (core.config, core.logging)
   3b. Domain / business            (domain.models, domain.services)
   3c. Repository / data access     (repository.*)
   3d. Schemas / DTOs               (schemas.*)
   3e. API layer                    (api.v1.*)
```

### Naming Conventions (Python)

| Element | Convention | Example |
|---------|------------|---------|
| Modules | `snake_case` | `order_service.py` |
| Classes | `PascalCase` | `OrderService` |
| Functions / Methods | `snake_case` | `get_orders_by_status()` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_ORDER_ITEMS` |
| Private members | `_leading_underscore` | `_validate_order()` |
| Type aliases | `PascalCase` | `OrderId = int` |
| Pydantic models (DTOs) | `PascalCase` + suffix | `CreateOrderRequest`, `OrderResponse` |
| Domain models | `PascalCase`, no suffix | `Order`, `MenuItem` |
| Repository classes | `PascalCase` + `Repository` | `OrderRepository` |
| Service classes | `PascalCase` + `Service` | `OrderService` |

## 2.3 React / TypeScript (Frontend) — Formatting & Linting

### Formatting Responsibilities

| Concern | Tool Role | Notes |
|---------|-----------|-------|
| Code formatting | Prettier | Default config. `printWidth: 80`, `singleQuote: true`, `trailingComma: 'all'` |
| Import sorting | `eslint-plugin-import` with `simple-import-sort` | Enforced via lint rule, not manual |

### Linting Responsibilities

| Concern | Tool Role | Severity |
|---------|-----------|----------|
| Code correctness | ESLint with `@typescript-eslint` | Error — blocks merge |
| React best practices | `eslint-plugin-react`, `eslint-plugin-react-hooks` | Error |
| Accessibility | `eslint-plugin-jsx-a11y` | Warning (Error for critical a11y) |
| Import hygiene | `eslint-plugin-import` | Error |
| No unused variables | `@typescript-eslint/no-unused-vars` | Error |
| No `any` type | `@typescript-eslint/no-explicit-any` | Error |

### Import Ordering Rules (Frontend)

```
1. React / framework imports       (react, react-dom, react-router)
2. Third-party libraries           (@reduxjs/toolkit, axios, react-hook-form)
3. App-level imports               (services, state, hooks, utils)
4. Feature / domain imports        (features/orders/*)
5. Component imports               (components/ui/*, components/smart/*)
6. Type-only imports               (import type { ... })
7. Style / asset imports           (*.css, *.svg)
```

### Naming Conventions (Frontend)

| Element | Convention | Example |
|---------|------------|---------|
| Components | `PascalCase` | `OrderList.tsx` |
| Hooks | `camelCase` with `use` prefix | `useOrderStatus()` |
| Services | `camelCase` | `orderApi.ts` |
| State slices | `camelCase` + `Slice` | `orderSlice.ts` |
| Types / Interfaces | `PascalCase` | `OrderResponse`, `CreateOrderPayload` |
| Constants | `UPPER_SNAKE_CASE` | `API_BASE_URL` |
| Test files | Same name + `.test.tsx` | `Button.test.tsx` |
| Utility functions | `camelCase` | `formatCurrency()` |

## 2.4 Linting Failure Policy

| Context | Policy |
|---------|--------|
| Local development | Format-on-save auto-fixes. Linting errors shown inline. Build is not blocked. |
| Pre-commit hook | Formatting and linting must pass. Commit is rejected on failure. |
| Pull Request | Lint check runs in CI. **PR cannot be merged** if any Error-level rule fails. |
| Warning-level issues | Must be triaged within the sprint. Not ignored indefinitely. |
| New rules adoption | New lint rules are introduced as Warnings for one sprint, then promoted to Errors. |

## 2.5 Relationship: Formatting → Linting → Code Review

```
┌──────────────┐     ┌──────────────┐     ┌──────────────────┐
│  Formatter   │ ──► │   Linter     │ ──► │   Code Review    │
│  (Automatic) │     │  (Automated) │     │   (Human)        │
│              │     │              │     │                  │
│ Whitespace   │     │ Correctness  │     │ Design decisions │
│ Line length  │     │ Type safety  │     │ Business logic   │
│ Quote style  │     │ Complexity   │     │ Architecture     │
│ Import order │     │ Security     │     │ Naming clarity   │
└──────────────┘     └──────────────┘     └──────────────────┘
       ▲                    ▲                      ▲
   Never discuss       Never discuss          Focus ONLY on
   in code review      in code review         what machines
                                              cannot judge
```

**Rule:** If a machine can enforce it, a human must never comment on it in a code review. Reviewers focus exclusively on design, correctness, naming clarity, and business logic.

---

# 3. Type Safety & Correctness Strategy

## 3.1 Type Safety Goals

### Backend (FastAPI / Python)

| Goal | Standard |
|------|----------|
| All function signatures typed | Every function has explicit parameter types and return types |
| No bare `dict` or `list` | Use `dict[str, Any]` only at serialization boundaries; prefer typed models |
| Pydantic models for all I/O | Every request body, response body, and config uses a Pydantic model |
| Domain models are typed dataclasses or Pydantic models | Core business objects carry their types |
| Repository methods return domain types | Never return raw `sqlite3.Row` or `dict` from a repository |
| No `# type: ignore` without justification | Every suppression must have an inline comment explaining why |

### Frontend (React / TypeScript)

| Goal | Standard |
|------|----------|
| `strict: true` in tsconfig | Enables `strictNullChecks`, `noImplicitAny`, `strictFunctionTypes` |
| All component props typed | Every component receives a typed props interface |
| API responses typed | Every API call returns a typed response, never `any` |
| State slices fully typed | Redux state, actions, and selectors are typed |
| No `as` type assertions | Use type guards or discriminated unions instead |
| No `any` or `unknown` leaks | Contained to API boundary adapters only, with explicit narrowing |

## 3.2 Static Typing Enforcement Strategy

### Python — mypy / pyright Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| `strict_mode` | Enabled | Catch implicit `Any`, missing return types, untyped defs |
| `disallow_untyped_defs` | `True` | Every function must have type annotations |
| `disallow_any_explicit` | `False` (but audited) | `Any` is allowed only at serialization boundaries |
| `warn_return_any` | `True` | Surfaces hidden `Any` propagation |
| `check_untyped_defs` | `True` | Even untyped functions are checked internally |
| `no_implicit_optional` | `True` | `Optional[str]` must be explicit, not inferred from `= None` |

### Adoption Strategy

| Phase | Scope | Timeline |
|-------|-------|----------|
| Phase 1 | Enable basic mode on `core/` and `schemas/` | Sprint 1 |
| Phase 2 | Enable strict mode on `domain/` and `repository/` | Sprint 2 |
| Phase 3 | Enable strict mode across entire backend | Sprint 3 |
| Phase 4 | Zero `type: ignore` suppressions without justification | Sprint 4 |

## 3.3 DTO vs Domain Type Discipline

This is a critical architectural boundary that type safety must enforce.

```
                    API Boundary                   Domain Core
                 ┌───────────────┐              ┌──────────────┐
  HTTP Request → │ CreateOrder   │  ──mapped──► │   Order      │
                 │ Request (DTO) │              │   (Domain)   │
                 └───────────────┘              └──────────────┘
                                                       │
                                                       ▼
                 ┌───────────────┐              ┌──────────────┐
  HTTP Response← │ OrderResponse │  ◄──mapped── │   Order      │
                 │ (DTO)         │              │   (Domain)   │
                 └───────────────┘              └──────────────┘
```

| Rule | Rationale |
|------|-----------|
| DTOs live in `schemas/` only | DTOs are API concerns, not business concerns |
| Domain models live in `domain/models/` only | Domain is framework-agnostic |
| DTOs never appear below the Service layer | Repositories do not know about HTTP shapes |
| Domain models may appear in any layer | They are the lingua franca of the system |
| Mapping happens in the Service layer | Service translates between DTO and Domain |
| DTOs and Domain models never inherit from each other | They evolve independently |

### Current Codebase Violation (Track 0)

In `main.py`, the `Order` Pydantic model serves simultaneously as HTTP request body, business object, and database shape. This triple-duty model is a correctness risk: changing the API contract silently changes internal business logic.

## 3.4 API Contract Typing Alignment

| Rule | Description |
|------|-------------|
| Backend DTOs are the source of truth | Frontend types must mirror backend DTOs exactly |
| Shared type definitions | Consider OpenAPI schema generation from FastAPI, consumed by frontend via codegen |
| Version alignment | Frontend types must be versioned alongside API versions (`v1/types.ts`) |
| No manual duplication | If a type is manually written on both sides, it will drift. Use generated types or a shared contract. |
| Nullable fields explicit | If the API returns `null`, the frontend type must say `| null`, not `| undefined` |

## 3.5 Eliminating Unsafe Typing

### Python — Eliminating `Any`

| Pattern | Problem | Solution |
|---------|---------|----------|
| `items: list` (no type param) | Unknown element types | `items: list[str]` or `items: list[OrderItem]` |
| `def get_orders() -> dict` | Unknown dict shape | Return a typed Pydantic model or dataclass |
| `row_factory = sqlite3.Row` then `dict(row)` | Untyped dict | Map to domain model in repository |
| `**kwargs` in service methods | Hides real parameters | Explicit named parameters with types |

### TypeScript — Eliminating `any` / `as`

| Pattern | Problem | Solution |
|---------|---------|----------|
| `response.data as Order[]` | Unsafe assertion | Runtime validation with Zod, or type guard |
| `const [data, setData] = useState<any>([])` | Untyped state | `useState<Order[]>([])` |
| `catch (error: any)` | Swallows type info | `catch (error: unknown)` + type narrowing |
| `event: any` in handlers | Loses event type | `event: React.ChangeEvent<HTMLSelectElement>` |

## 3.6 How Types Protect Refactoring Safety

Types are not documentation—they are **compile-time regression tests**:

1. **Rename a field** → Type checker finds every usage that must update.
2. **Change a return type** → Every caller is validated automatically.
3. **Remove an optional field** → Null checks that relied on it are surfaced.
4. **Add a required field** → Every construction site must provide it.
5. **Change an enum variant** → Every `switch`/`match` must handle the new case.

> **Without strict typing, every refactor is a gamble. With strict typing, the compiler tells you exactly what broke.**

---

# 4. Testing Strategy v1

## 4.1 Testing Pyramid

```
                    ┌───────┐
                    │  E2E  │     ~5% of tests
                    │ Tests │     Slow, expensive, few
                    ├───────┤
                 ┌──┤       ├──┐
                 │ Integration │  ~20% of tests
                 │   Tests     │  Medium speed, real boundaries
                 ├─────────────┤
              ┌──┤             ├──┐
              │    Unit Tests     │  ~75% of tests
              │    (Isolated)     │  Fast, cheap, many
              └───────────────────┘
```

| Level | Speed Target | Isolation | What It Validates |
|-------|-------------|-----------|-------------------|
| Unit | < 50ms per test | Complete (mocked deps) | Single function/class correctness |
| Integration | < 2s per test | Partial (real DB, mocked externals) | Layer boundaries, data flow |
| E2E | < 30s per test | None (full stack) | Critical user journeys |

### Test Budget

| Layer | Count Target | Run Frequency |
|-------|-------------|---------------|
| Unit | 200+ | Every commit, pre-push |
| Integration | 50+ | Every PR, CI pipeline |
| E2E | 10–20 | Nightly, pre-release |

## 4.2 Backend Testing Boundaries

### What MUST Be Unit Tested

| Layer | What to Test | What to Mock |
|-------|-------------|-------------|
| **Domain Models** | Validation rules, state transitions, computed properties | Nothing (pure logic) |
| **Domain Services** | Business logic, orchestration, error cases | Repository interfaces |
| **DTOs / Schemas** | Serialization, deserialization, validation constraints | Nothing (pure data) |
| **Utility Functions** | Pure transformations, formatters, parsers | Nothing |

### What MUST Be Integration Tested

| Layer | What to Test | What Is Real |
|-------|-------------|-------------|
| **API Endpoints** | HTTP status codes, request/response shapes, auth | FastAPI TestClient, in-memory DB |
| **Repository** | SQL correctness, data mapping, query behavior | Real SQLite (in-memory) |
| **Service + Repository** | End-to-end business flows through real data layer | Service, Repository, in-memory DB |

### What Should NOT Be Tested

| Don't Test | Why |
|-----------|-----|
| Framework internals (FastAPI routing mechanics) | Tested by the framework maintainers |
| Third-party library behavior (Pydantic validation engine) | Trust the library; test your *usage* of it |
| Private methods directly | Test through the public interface |
| Logging output content | Fragile, low value. Test that logging *occurs* only if critical. |
| Configuration file parsing | Unless custom parsing logic exists |

### Current Test Gaps (Track 0 → Track 2)

| File | Current State | Track 2 Requirement |
|------|---------------|---------------------|
| `test_order_service.py` | References non-existent `OrderService` | Must test real service logic once implemented |
| `test_orders_endpoint.py` | Imports monolith `main.py`, no DB isolation | Must use TestClient with in-memory DB fixture |
| Repository tests | Do not exist | Must validate SQL queries against in-memory SQLite |
| DTO tests | Do not exist | Must validate serialization edge cases |

## 4.3 Frontend Testing Boundaries

### What MUST Be Unit Tested

| Element | What to Test | How |
|---------|-------------|-----|
| **UI Components** | Rendering, props, visual states, accessibility | React Testing Library |
| **Hooks** | State transitions, side effect triggers | `renderHook` from Testing Library |
| **Utility functions** | Pure transformations | Direct function calls |
| **Redux slices** | Reducer logic, action creators | Direct reducer calls |

### What MUST Be Integration Tested

| Element | What to Test | How |
|---------|-------------|-----|
| **Smart Components** | User interactions, data fetching, state updates | React Testing Library + MSW (Mock Service Worker) |
| **Page-level flows** | Multi-component interactions, routing | React Testing Library + Router wrapper |

### What Should NOT Be Tested (Frontend)

| Don't Test | Why |
|-----------|-----|
| CSS / visual pixel matching | Use visual regression tools separately |
| Third-party component internals | Trust the library |
| Redux store wiring (that `Provider` works) | Framework responsibility |
| Exact text content (unless business-critical) | Fragile, breaks on copy changes |

### Component Testing Philosophy

```
┌─────────────────────────────────────────────────┐
│  Test the component the way a user uses it.     │
│                                                 │
│  ✅ Find elements by role, label, text          │
│  ✅ Simulate user events (click, type, submit)  │
│  ✅ Assert visible outcomes                     │
│                                                 │
│  ❌ Don't test internal state directly          │
│  ❌ Don't assert on CSS classes                 │
│  ❌ Don't use implementation-detail selectors   │
└─────────────────────────────────────────────────┘
```

## 4.4 Test Coverage Philosophy

### What Matters vs Vanity Metrics

| Metric | Value | Guidance |
|--------|-------|----------|
| Line coverage | Vanity | 100% line coverage can still miss edge cases |
| Branch coverage | Useful | Ensures conditional logic is tested |
| Mutation testing score | Most valuable | Proves tests actually catch bugs |
| Critical path coverage | **Non-negotiable** | Every happy path and every error path for business-critical flows |

### Coverage Targets

| Layer | Minimum | Aspiration |
|-------|---------|------------|
| Domain models + services | 90% branch | 95% branch |
| Repository layer | 80% branch | 90% branch |
| API endpoints | 85% branch | 90% branch |
| UI components | 80% branch | 85% branch |
| Utility functions | 95% branch | 100% branch |

### Coverage Anti-Patterns to Avoid

| Anti-Pattern | Why It's Harmful |
|-------------|-----------------|
| Testing trivial getters/setters to inflate coverage | False confidence |
| Writing tests after the fact to hit a number | Tests don't drive design |
| Asserting `expect(true).toBe(true)` | Test exists but proves nothing |
| Snapshot tests as primary strategy | Break on any change, rarely reviewed |

---

# 5. Test Data & Determinism Strategy

## 5.1 Factory-Based Test Data Strategy

**Rule:** Test data must never be created inline with magic values. Use factories.

### Factory Pattern (Backend — Python)

Define factory functions or classes that produce valid domain objects with sensible defaults:

```
OrderFactory
├── .create()                    → Valid Order with defaults
├── .create(status="Completed")  → Valid Order with override
├── .create_batch(5)             → List of 5 valid Orders
└── .create_invalid()            → Order with known-invalid state
```

### Factory Rules

| Rule | Rationale |
|------|-----------|
| Every factory produces a valid object by default | Tests that need invalid state must be explicit about it |
| Factories use sequential, predictable IDs | No random UUIDs in unit tests—makes debugging deterministic |
| Factories do not hit the database | They produce in-memory objects; persistence is a separate step |
| Shared factories live in `tests/factories/` | Single source of truth for test data shapes |
| Frontend factories mirror backend DTOs | Ensures test data matches API contracts |

## 5.2 Test Isolation Rules

| Rule | Implementation |
|------|----------------|
| Each test starts with a clean state | Database is reset before each test (or use transactions that roll back) |
| Tests do not depend on execution order | Shuffling test order must not cause failures |
| Tests do not share mutable state | No module-level variables mutated across tests |
| Tests do not depend on wall-clock time | Inject a clock/time provider; freeze time in tests |
| Tests do not depend on filesystem | Use in-memory alternatives or temp directories |
| Tests do not call external services | Mock all HTTP calls, message queues, etc. |

## 5.3 Database Handling During Tests

| Strategy | When to Use |
|----------|-------------|
| In-memory SQLite | Unit and integration tests — fast, disposable, no cleanup needed |
| Transaction rollback | Integration tests — start transaction, run test, rollback. Zero pollution. |
| Dedicated test database | E2E tests — separate DB instance, reset between suites |
| Never use production data | Under any circumstances. Not even anonymized copies. |

### Current Violation

`test_orders_endpoint.py` imports `app` from `backend.main`, which connects to the file-based SQLite database (`./database/hotel_orders.db`). This means:
- Tests mutate the development database.
- Tests are order-dependent (data from previous runs leaks).
- Tests fail on CI where the database file doesn't exist.

## 5.4 Deterministic Test Execution Principles

| Principle | Rule |
|-----------|------|
| No randomness | Tests must not use `random.random()`, `uuid4()`, or `datetime.now()` without freezing/seeding |
| No network calls | All external HTTP must be mocked (responses library, httpx mock, MSW) |
| No sleep/wait | Tests must not `time.sleep()`. Use event-driven waits or fake timers. |
| No environment leakage | Tests must not rely on env vars set by the developer's machine |
| Parallel-safe | Tests must pass when run in parallel (no shared filesystem, no port conflicts) |

## 5.5 Mocking vs Real Dependencies

| Dependency Type | Guidance |
|-----------------|----------|
| Database | **Real** (in-memory SQLite) for integration, **Mocked** for unit |
| External HTTP APIs | **Always mocked** — use `responses`, `httpx_mock`, or MSW |
| File system | **Mocked** or temp directory — never write to real paths |
| Time / Clock | **Frozen** — use `freezegun` (Python) or `jest.useFakeTimers()` (JS) |
| Logging | **Real** (but don't assert on output format) |
| Configuration | **Overridden** — inject test-specific config, never rely on `.env` |
| Message queues | **Mocked** — unless testing the queue integration specifically |

### Mocking Anti-Patterns

| Anti-Pattern | Why It's Dangerous |
|-------------|-------------------|
| Mocking the thing you're testing | You're testing the mock, not the code |
| Mocking too deep (3+ layers) | Tests become brittle and tightly coupled to implementation |
| Not verifying mock interactions | Mock is configured but nobody checks it was called correctly |
| Using `mock.patch` on private methods | Breaks encapsulation, couples test to implementation |

## 5.6 Common Causes of Flaky Tests

| Cause | Prevention |
|-------|------------|
| Shared mutable state between tests | Isolate every test; reset state in `setUp`/`beforeEach` |
| Time-dependent assertions | Freeze time; never assert on `datetime.now()` |
| Network calls to real services | Mock all external I/O |
| Race conditions in async tests | Use proper async test utilities; await all promises |
| Database ordering assumptions | Use explicit `ORDER BY` in queries; don't assume insertion order |
| Port conflicts | Use dynamic port allocation or unique ports per test |
| Filesystem assumptions | Use `tmp_path` (pytest) or `os.tmpdir` |
| Floating-point comparison | Use `pytest.approx()` or `toBeCloseTo()` |

## 5.7 Test Naming & Organization Standards

### Naming Convention

```
test_<unit>_<scenario>_<expected_outcome>

Examples:
  test_order_service_create_order_with_valid_data_returns_order
  test_order_service_create_order_with_empty_items_raises_validation_error
  test_order_repository_get_by_id_with_nonexistent_id_returns_none
```

### File Organization

```
tests/
├── conftest.py                    # Shared fixtures (DB session, factories, auth helpers)
├── factories/
│   ├── order_factory.py           # Order test data factory
│   └── menu_item_factory.py       # MenuItem test data factory
├── unit/
│   ├── domain/
│   │   ├── test_order_model.py
│   │   └── test_order_service.py
│   ├── schemas/
│   │   └── test_order_dto.py
│   └── utils/
│       └── test_formatters.py
├── integration/
│   ├── api/
│   │   └── test_orders_endpoint.py
│   └── repository/
│       └── test_order_repository.py
└── e2e/
    └── test_order_workflow.py
```

### Frontend Test Organization

```
src/
├── components/
│   └── ui/
│       ├── Button.tsx
│       └── Button.test.tsx        # Co-located with component
├── features/
│   └── orders/
│       ├── OrderList.tsx
│       └── OrderList.test.tsx     # Co-located with feature component
├── hooks/
│   ├── useOrderStatus.ts
│   └── useOrderStatus.test.ts    # Co-located with hook
└── __mocks__/
    └── handlers.ts                # MSW request handlers (shared)
```

---

# 6. Refactoring Playbook (Boy Scout Rule)

## 6.1 Incremental Refactoring Philosophy

> *"Leave the code better than you found it — but never leave it broken."*

Refactoring is not a project. It is a **daily discipline**. Every PR may include a small, bounded improvement alongside the feature work, provided:

1. The refactoring is **separable** from the feature change.
2. The refactoring has **test coverage** (before and after).
3. The refactoring does not change **observable behavior**.

### Refactoring Budget Rule

| PR Type | Refactoring Allowance |
|---------|----------------------|
| Feature PR | Up to 20% of changed lines may be refactoring |
| Bug fix PR | Refactoring only if directly related to the bug |
| Dedicated refactoring PR | 100% refactoring, must have its own ticket |

## 6.2 What Qualifies as "Safe Refactoring"

| Safe ✅ | Unsafe ❌ |
|---------|-----------|
| Rename variable/function for clarity | Change public API signatures |
| Extract method from a long function | Move logic across architectural layers |
| Replace magic number with named constant | Change database schema |
| Simplify a conditional expression | Modify business rules |
| Remove dead code (verified unused) | Remove code that "looks" unused |
| Add type annotations | Change runtime behavior via type changes |
| Move a function to a better module (with re-export) | Rewrite a module from scratch |

## 6.3 When Refactoring Should Be Avoided

| Situation | Why |
|-----------|-----|
| No test coverage exists for the code | You cannot verify you didn't break it |
| You are in a release freeze | Risk/reward ratio is wrong |
| The refactoring crosses multiple modules | Too large for a drive-by improvement; needs its own PR |
| You don't understand the business context | You may introduce subtle behavior changes |
| The code is generated or third-party | It will be overwritten or is not your responsibility |

## 6.4 How to Refactor Without Breaking Production

### The Strangler Fig Pattern (for large refactors)

```
Step 1: Write the new implementation alongside the old one
Step 2: Route a small percentage of traffic to the new implementation
Step 3: Validate correctness (tests + monitoring)
Step 4: Gradually increase traffic to the new implementation
Step 5: Remove the old implementation once 100% migrated
```

### The Parallel Run Pattern (for critical logic)

```
Step 1: Run both old and new logic for every request
Step 2: Compare outputs (log discrepancies, don't affect users)
Step 3: When discrepancy rate is 0%, switch to new logic
Step 4: Remove old logic
```

### For This Codebase Specifically

The migration from the monolithic `main.py` to the layered architecture (filling in placeholder files) should follow this sequence:

1. **Extract one endpoint at a time** — Move `create_order` from `main.py` to the layered stack.
2. **Keep `main.py` working** — Both old and new paths exist temporarily.
3. **Integration test both paths** — Verify identical behavior.
4. **Remove old path from `main.py`** — Only after new path is tested.
5. **Repeat for next endpoint.**

## 6.5 Refactoring Workflow in PRs

| Step | Action |
|------|--------|
| 1 | Create a separate commit for refactoring (not mixed with feature commits) |
| 2 | Title the commit clearly: `refactor: extract OrderService.create_order from main.py` |
| 3 | Ensure tests pass before AND after the refactoring commit |
| 4 | PR description must explain: What changed, Why, What did NOT change |
| 5 | Reviewer verifies: No behavior change, tests still pass, architecture alignment |

## 6.6 Handling Technical Debt Responsibly

### Technical Debt Classification

| Severity | Description | Response |
|----------|-------------|----------|
| **Critical** | Debt that causes production incidents or data loss | Fix immediately, no ticket needed |
| **High** | Debt that blocks feature development | Fix in current sprint |
| **Medium** | Debt that slows development but has workarounds | Ticket in backlog, fix within 2 sprints |
| **Low** | Cosmetic debt, naming issues, minor duplication | Boy Scout Rule — fix when you're in the area |

### Debt Tracking

| Rule | Implementation |
|------|----------------|
| Every known debt item gets a ticket | No invisible debt |
| Tickets are tagged with `tech-debt` label | Easy to filter and prioritize |
| Each sprint allocates 15-20% capacity to debt | Prevents debt from growing unbounded |
| Debt is reviewed in sprint planning | Not ignored until a "debt sprint" |

## 6.7 Documentation Expectations During Refactors

| What to Document | Where |
|-----------------|-------|
| Why the refactoring was done | PR description |
| What the old behavior was | PR description (before/after) |
| Any temporary dual-path logic | Inline code comment with TODO and ticket number |
| Updated architecture diagrams (if boundaries changed) | `docs/` folder |
| Migration guide (if public APIs changed) | `CHANGELOG.md` or `docs/migration/` |

---

# 7. Anti-Pattern Elimination Guide

## 7.1 God Services

### How to Recognize
- A service class with 500+ lines
- A service that handles unrelated business domains (orders AND menu AND notifications)
- A service with 15+ public methods
- A service that directly calls the database (bypassing the repository)

### Why It's Dangerous at Scale
- Every feature change touches the same file → merge conflicts
- Impossible to unit test in isolation → tests are slow and brittle
- New team members cannot understand the full scope → onboarding slows down
- Violates Single Responsibility → changes in one domain break another

### How to Remove Incrementally
1. Identify cohesive method groups within the God Service
2. Extract one group into a new, focused service
3. The God Service delegates to the new service initially
4. Update callers to use the new service directly
5. Remove the delegation from the God Service
6. Repeat until the God Service is decomposed

### Current Violation
`main.py` is simultaneously the router, the service, and the repository. All 75 lines are a single God Module.

## 7.2 Fat Controllers (Fat Routers)

### How to Recognize
- An endpoint handler that contains business logic (validation, calculations, state transitions)
- An endpoint handler that directly queries the database
- An endpoint handler longer than 10–15 lines
- An endpoint handler with multiple `if/else` branches for business rules

### Why It's Dangerous at Scale
- Business logic is duplicated if the same operation is needed elsewhere (e.g., CLI, background job)
- Impossible to unit test business logic without HTTP overhead
- Endpoint handler becomes a mini-God-function

### How to Remove Incrementally
1. Identify business logic inside the handler
2. Move it to a service method (create if needed)
3. Handler becomes: parse request → call service → return response
4. Handler should be 5–8 lines maximum

### Current Violation
Every endpoint in `main.py` opens a DB connection, executes SQL, and returns results—all inside the handler.

## 7.3 Duplicated Business Logic

### How to Recognize
- The same validation rule appears in multiple places
- Copy-pasted SQL queries with minor variations
- Identical error handling patterns repeated across files
- Frontend and backend both implement the same calculation

### Why It's Dangerous at Scale
- Fix a bug in one copy, forget the other → inconsistent behavior
- Changing a rule requires finding every copy → error-prone
- Tests may cover one copy but not the other → false confidence

### How to Remove Incrementally
1. Identify all copies of the duplicated logic (use grep/search)
2. Extract the logic into a single function/method in the appropriate layer
3. Replace all copies with calls to the single function
4. Ensure tests cover the single function
5. Remove dead code from the original locations

### Current Violation
- Database connection logic (`get_db_connection()`) is called in every handler instead of being managed by a repository or connection pool.
- Role checking (`if role not in ["staff", "admin"]`) is inline in handlers instead of a middleware/dependency.

## 7.4 Hidden Coupling

### How to Recognize
- Module A imports from Module B's internal (private) members
- A change in one module unexpectedly breaks a distant module
- Two modules share the same database table but don't know about each other
- Global mutable state is read/written by multiple modules

### Why It's Dangerous at Scale
- Impossible to reason about change impact
- Refactoring one module cascades unpredictably
- Testing requires setting up unrelated modules

### How to Remove Incrementally
1. Map all dependencies between modules (draw a dependency graph)
2. Identify hidden couplings (shared globals, shared DB tables, circular imports)
3. Introduce explicit interfaces (abstract base classes, protocols)
4. Replace direct imports with dependency injection
5. Enforce that each module only depends on abstractions, not implementations

### Current Violation
- Frontend `api.js` (hardcoded URLs) is tightly coupled to backend route names (`/getMenu`, `/createOrder`). Renaming a route breaks the frontend silently.
- `main.py` uses `sqlite3.Row` dict coercion—the API response shape is coupled to the database column names.

## 7.5 Leaky Abstractions

### How to Recognize
- A repository method returns a database-specific type (`sqlite3.Row`, `ResultProxy`)
- A service exposes HTTP status codes in its return type
- An API endpoint leaks internal error messages or stack traces
- A frontend component knows about database column names

### Why It's Dangerous at Scale
- Changing the database engine requires changing service and API layers
- Internal implementation details become part of the public API contract
- Error messages reveal system internals to attackers (OWASP risk)

### How to Remove Incrementally
1. Identify where internal types cross layer boundaries
2. Define explicit boundary types (domain models, DTOs)
3. Add mapping functions at each boundary
4. Ensure the outer layer never sees the inner layer's types

### Current Violation
- `main.py` returns `dict(row)` directly from `sqlite3.Row`—database columns are the API contract.
- Error messages in `HTTPException` expose internal details (e.g., `"Unauthorized"` without structured error codes).

## 7.6 Over-Engineered Abstractions

### How to Recognize
- An interface/abstract class with only one implementation and no foreseeable second
- A factory pattern for creating a single type
- 5 layers of indirection to do a simple CRUD operation
- Generic type parameters that are never used with more than one type

### Why It's Dangerous at Scale
- Increases cognitive load for new team members
- Slows down simple changes with ceremony
- Creates the illusion of flexibility without real benefit
- More code to maintain = more bugs

### How to Remove Incrementally
1. Apply YAGNI (You Ain't Gonna Need It): if the abstraction has one implementation, inline it
2. Remove unnecessary interfaces — bring them back only when a second implementation is needed
3. Simplify generic types to concrete types where only one type is ever used
4. Delete factory methods that construct only one type

### Current Guidance for This Codebase
The `base.py` repository placeholder should define a minimal abstract interface. **Do not** create a generic `BaseRepository[T]` with 20 methods unless the system actually has 5+ entity types. Start concrete, abstract when needed.

## 7.7 Improper Dependency Direction

### How to Recognize
```
❌ WRONG: Domain → Infrastructure
           Order model imports from sqlite3
           OrderService imports from FastAPI

✅ CORRECT: Infrastructure → Domain
            Repository imports Order model
            Router imports OrderService
```

- Domain models import from framework or infrastructure packages
- A service method accepts an HTTP request object
- A domain model contains serialization logic (`.to_json()`)
- Business rules reference external service implementation details

### Why It's Dangerous at Scale
- Domain logic becomes untestable without framework booting
- Swapping infrastructure (SQLite → PostgreSQL) requires rewriting business logic
- Framework upgrades break domain logic

### How to Remove Incrementally
1. Audit every import in `domain/` — it must never import from `api/`, `repository/`, `core/`
2. Audit every import in `repository/` — it may import from `domain/` but never from `api/`
3. Introduce Dependency Inversion: services accept repository *interfaces*, not implementations
4. Use FastAPI's `Depends()` for dependency injection at the router level

### Dependency Direction Rule

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│   api/  ──►  domain/services  ──►  domain/models     │
│    │              │                     ▲             │
│    │              ▼                     │             │
│    │         repository/  ──────────────┘             │
│    │              │                                   │
│    │              ▼                                   │
│    │         core/ (config, logging, security)        │
│    │                                                  │
│    ▼                                                  │
│   schemas/ (DTOs)                                     │
│                                                      │
└──────────────────────────────────────────────────────┘

Arrows show "depends on" direction.
domain/models depends on NOTHING.
```

## 7.8 Anti-Pattern Summary Table

| Anti-Pattern | Recognition Signal | Risk Level | Elimination Approach |
|-------------|-------------------|------------|---------------------|
| God Service | 500+ line service, 15+ methods | 🔴 Critical | Decompose by cohesion |
| Fat Controller | Business logic in handlers | 🔴 Critical | Extract to service layer |
| Duplicated Logic | Same validation in 2+ places | 🟡 High | Extract to shared function |
| Hidden Coupling | Shared globals, silent dependencies | 🔴 Critical | Explicit interfaces + DI |
| Leaky Abstraction | DB types in API responses | 🟡 High | Boundary types + mapping |
| Over-Engineering | 1 interface, 1 implementation, 0 reason | 🟢 Medium | YAGNI — inline until needed |
| Improper Dependency | Domain imports infrastructure | 🔴 Critical | Invert dependencies |

---

# 8. Code Review & Quality Gates

## 8.1 Enterprise-Grade PR Checklist

Every PR must be evaluated against this checklist. Reviewers should use it systematically.

### Architecture & Design

- [ ] Changes respect layer boundaries (Router → Service → Repository → Domain)
- [ ] No new cross-layer imports (e.g., router importing repository directly)
- [ ] New modules are placed in the correct folder
- [ ] Dependency direction is correct (see Section 7.7)
- [ ] No new God Services or Fat Controllers introduced

### Correctness & Type Safety

- [ ] All new functions have type annotations (parameters + return)
- [ ] No new `Any` / `any` types without justification
- [ ] No new `# type: ignore` without inline explanation
- [ ] DTOs and domain models are separate
- [ ] Edge cases are handled (nulls, empty collections, boundary values)

### Testing

- [ ] New business logic has unit tests
- [ ] New endpoints have integration tests
- [ ] Tests are deterministic (no randomness, no network calls)
- [ ] Test names follow the naming convention
- [ ] No flaky test indicators (sleep, real time, shared state)
- [ ] Coverage does not decrease

### Code Quality

- [ ] Formatter and linter pass with zero errors
- [ ] No duplicated logic
- [ ] Functions are under 30 lines (or justified)
- [ ] Files are under 300 lines (or justified)
- [ ] Cyclomatic complexity is under 10 per function
- [ ] Dead code is removed, not commented out
- [ ] Magic numbers are replaced with named constants

### Security (OWASP Awareness)

- [ ] No secrets, tokens, or passwords in code
- [ ] Input validation is present for all user input
- [ ] SQL queries use parameterized statements (no string concatenation)
- [ ] Error messages do not expose internal system details
- [ ] Authentication/authorization is enforced at the appropriate layer
- [ ] CORS and security headers are configured properly

### Documentation & Readability

- [ ] Public functions have docstrings
- [ ] Complex business logic has inline comments explaining *why* (not *what*)
- [ ] PR description explains the change and its motivation
- [ ] Breaking changes are documented

## 8.2 Review Comment Severity Levels

| Severity | Label | Meaning | Action Required |
|----------|-------|---------|-----------------|
| 🔴 **Blocker** | `blocker:` | Correctness issue, security risk, data loss risk | Must fix before merge |
| 🟠 **Major** | `major:` | Architecture violation, missing tests, poor design | Must fix before merge |
| 🟡 **Minor** | `minor:` | Naming improvement, minor refactoring opportunity | Should fix, can be a follow-up ticket |
| 🔵 **Suggestion** | `suggestion:` | Alternative approach, stylistic preference | Optional, author decides |
| 💬 **Question** | `question:` | Clarification needed, learning opportunity | Must respond, no code change required |
| ✅ **Praise** | `praise:` | Good pattern, clean code, well-tested | No action — celebrate good work |

### Escalation Policy

| Situation | Response |
|-----------|----------|
| Author disagrees with a Blocker | Tech lead arbitrates. Default to the safer option. |
| Author disagrees with a Major | Discussion in PR. If unresolved after 2 rounds, tech lead decides. |
| PR has 5+ Blockers | PR should be closed and re-scoped. Something went wrong upstream. |
| Reviewer is unavailable for 24h+ | Assign a secondary reviewer. PRs must not block for more than 1 business day. |

## 8.3 Non-Negotiable Quality Gates

These gates are **automated** and **cannot be overridden by humans**:

| Gate | Enforcement |
|------|-------------|
| All tests pass | CI pipeline blocks merge on any failure |
| Linting passes (Error-level) | CI pipeline blocks merge |
| Type checking passes | CI pipeline blocks merge |
| No decrease in branch coverage | CI pipeline blocks merge (with tolerance of -1%) |
| No secrets in code | Secret scanning tool blocks merge |
| PR has at least 1 approved review | Branch protection rule |
| PR is up-to-date with target branch | Branch protection rule |

## 8.4 Test Expectations Per PR

| Change Type | Test Requirement |
|-------------|-----------------|
| New endpoint | Integration test covering happy path + error paths |
| New service method | Unit test covering all branches |
| New domain model | Unit test for validation + state transitions |
| Bug fix | Regression test that fails without the fix, passes with it |
| Refactoring | Existing tests must pass unchanged (proves behavior preservation) |
| UI component | Render test + interaction test for stateful components |

## 8.5 Architecture Boundary Enforcement

| Boundary | Enforcement Method |
|----------|-------------------|
| Router must not import Repository | Import linting rule (`import-linter` or custom) |
| Domain must not import Infrastructure | Import linting rule |
| DTOs must not appear below Service layer | Code review checklist item |
| Frontend components must not call API directly | API calls only in services/hooks |
| State mutations only through Redux actions | ESLint rule for no direct store mutation |

---

# 9. Maintainability Metrics & Health Baseline

## 9.1 What "Maintainable" Means for This System

A system is maintainable when:

1. **A new developer can make their first meaningful PR within 3 days** of onboarding.
2. **A bug fix takes hours, not days**, because the relevant code is easy to find and isolate.
3. **A feature change in one domain does not break another domain.**
4. **The test suite runs in under 5 minutes** and provides high confidence.
5. **Refactoring is safe** because types and tests catch regressions before production.
6. **Technical debt is visible, tracked, and actively managed.**

## 9.2 Complexity Thresholds

| Metric | Threshold | Action |
|--------|-----------|--------|
| Cyclomatic complexity per function | ≤ 10 | Warning at 10, Error at 15 |
| Cognitive complexity per function | ≤ 15 | Warning at 15, Error at 20 |
| Function length | ≤ 30 lines | Split into smaller functions |
| Class length | ≤ 200 lines | Consider decomposition |
| Method count per class | ≤ 10 public methods | Split into cohesive classes |
| Nesting depth | ≤ 3 levels | Use early returns, extract methods |
| Function parameter count | ≤ 5 | Use parameter objects or builder pattern |

## 9.3 File & Module Size Guidelines

| Guideline | Threshold | Rationale |
|-----------|-----------|-----------|
| Python file | ≤ 300 lines | Files over 300 lines are hard to navigate |
| TypeScript/TSX file | ≤ 250 lines | Component files should be focused |
| Test file | ≤ 400 lines | Test files can be longer due to setup, but should still be focused |
| Module (directory) | ≤ 15 files | Beyond 15, consider sub-modules |
| Import count per file | ≤ 15 | Too many imports suggest the file has too many responsibilities |

## 9.4 Dependency Graph Discipline

| Rule | Rationale |
|------|-----------|
| No circular dependencies | Circular deps make refactoring and testing impossible |
| Dependency depth ≤ 4 layers | Deeper chains are harder to reason about |
| Each module has a single public interface | Internal structure is hidden from consumers |
| Shared utilities in `utils/` or `core/` only | No utility code buried in feature modules |
| Third-party deps are wrapped | Direct use of third-party APIs only in adapter layers |

### Dependency Health Checks

| Check | Frequency |
|-------|-----------|
| Circular dependency detection | Every PR (automated) |
| Unused dependency detection | Monthly |
| Dependency version audit (security) | Weekly (automated) |
| Dependency graph visualization | Quarterly (manual review) |

## 9.5 Code Churn Awareness

| Indicator | What It Means | Action |
|-----------|--------------|--------|
| File changed in 80%+ of PRs | Hotspot — likely a God Module | Investigate for decomposition |
| File with 5+ authors in 30 days | High contention point | Consider ownership boundaries |
| File with increasing complexity per change | Technical debt accumulating | Schedule dedicated refactoring |
| Test file changing without production file | Fragile tests | Investigate test quality |
| Production file changing without test file | Missing test coverage | Add coverage before next change |

## 9.6 Test Health Indicators

| Indicator | Healthy | Unhealthy |
|-----------|---------|-----------|
| Test suite duration | < 5 min (unit), < 15 min (full) | > 15 min unit, > 30 min full |
| Flaky test rate | < 1% of runs | > 5% of runs |
| Test-to-code ratio | 1:1 to 2:1 (lines) | < 0.5:1 or > 4:1 |
| Time since last test failure investigation | < 1 week | > 1 month (ignored failures) |
| Percentage of PRs with test changes | > 70% | < 30% |
| Mutation testing score | > 80% | < 50% |

## 9.7 Documentation Expectations

| Document | Owner | Update Frequency |
|----------|-------|-----------------|
| `README.md` | Tech Lead | Every major feature or onboarding change |
| API documentation (OpenAPI) | Backend devs | Every endpoint change (auto-generated preferred) |
| Architecture Decision Records (ADRs) | Architects | Every significant design decision |
| Runbook (operations) | SRE / DevOps | Every infrastructure or deployment change |
| Component Storybook (frontend) | Frontend devs | Every new UI component |
| Onboarding guide | Tech Lead | Quarterly |

### Documentation Anti-Patterns

| Anti-Pattern | Why It's Harmful |
|-------------|-----------------|
| Documentation in a separate wiki nobody reads | Out of date within a week |
| Comments that describe *what* code does | Redundant with code; gets stale |
| No documentation at all | Knowledge lives only in people's heads |
| Documentation in PR descriptions only | Lost after merge; not searchable |

### Documentation Standards

| Do ✅ | Don't ❌ |
|-------|----------|
| Document *why* a decision was made | Document *what* the code does line by line |
| Keep docs close to code (in-repo) | Maintain a separate wiki |
| Use auto-generated API docs | Write API docs by hand |
| Write ADRs for non-obvious decisions | Assume everyone knows the context |
| Include examples in docstrings | Write abstract descriptions without examples |

---

# 10. Enterprise Concerns Addressed

This section maps Track 2 standards back to enterprise requirements.

| Enterprise Concern | How Track 2 Addresses It |
|-------------------|--------------------------|
| **Code Consistency & Readability** | Opinionated formatting (Section 2), naming conventions, import ordering, file size limits |
| **Static Correctness & Refactor Safety** | Strict typing (Section 3), mypy/pyright/TSConfig strict mode, type-protected refactoring |
| **Regression Prevention** | Testing pyramid (Section 4), deterministic tests (Section 5), quality gates (Section 8.3) |
| **Sustainable Refactoring** | Boy Scout Rule (Section 6), Strangler Fig pattern, refactoring workflow, debt tracking |
| **Anti-Pattern Elimination** | Recognition guides, incremental removal strategies, current violations cataloged (Section 7) |
| **Team Scalability** | Shared standards language, automated enforcement, PR checklists, severity levels |
| **Long-Term Maintainability** | Complexity thresholds, dependency discipline, code churn tracking, documentation standards (Section 9) |
| **Engineering Governance** | Non-negotiable quality gates, automated enforcement, escalation policies |
| **Security Awareness** | PR security checklist (OWASP-aligned), no secrets in code, input validation, parameterized queries |
| **Observability & Debugging** | Structured logging standards, correlation IDs, test health indicators |

---

# 11. Risks & Trade-offs

## 11.1 Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Team resistance to strict linting | Medium | Medium | Phase in rules gradually (Warning → Error). Explain the "why" behind each rule. |
| Over-investment in test coverage targets | Medium | Medium | Focus on branch coverage and mutation score, not line coverage. |
| Analysis paralysis during code review | Low | High | Enforce 24h review SLA. Use severity levels to prioritize. |
| Strict typing slowing down prototyping | Medium | Low | Allow `# type: ignore[todo]` during prototyping, but require cleanup before merge. |
| Boy Scout Rule causing scope creep in PRs | Medium | Medium | Enforce 20% refactoring budget. Separate refactoring commits. |
| Factory-based test data adding boilerplate | Low | Low | Invest upfront. Factories pay dividends across hundreds of tests. |
| Documentation becoming stale | High | Medium | Keep docs in-repo, auto-generate where possible, review in sprint planning. |

## 11.2 Trade-offs

| Decision | Benefit | Cost |
|----------|---------|------|
| Opinionated formatting (no config) | Zero debate, consistent code | Developers lose personal style preferences |
| Strict typing everywhere | Refactoring safety, fewer runtime errors | Slower initial development, steeper learning curve |
| Mandatory PR reviews | Knowledge sharing, defect prevention | Slower merge velocity (mitigated by 24h SLA) |
| Deterministic test data (no randomness) | Reproducible failures, easy debugging | Must manually design edge cases (no property-based testing) |
| Separating DTOs from domain models | Clean boundaries, independent evolution | More mapping code, slight overhead |
| 15-20% sprint capacity for tech debt | Debt never grows unbounded | 15-20% less feature capacity per sprint |
| Non-negotiable quality gates | Consistent quality floor | Occasional false positives block merges |

## 11.3 Track 0 → Track 2 Regression Prevention Matrix

| Track 0 Behavior | Track 2 Prevention Mechanism |
|------------------|------------------------------|
| All code in `main.py` | Import linting rules enforce layer boundaries |
| No type annotations | mypy strict mode blocks merge without types |
| No input validation | Pydantic DTOs enforce schema validation at API boundary |
| Hardcoded DB path | Config management via Pydantic `Settings` + env vars |
| Inline SQL in handlers | Repository pattern; handlers must not import `sqlite3` |
| Role check via query parameter | Security middleware / dependency injection |
| No error handling | Centralized exception middleware + custom error taxonomy |
| `print()` debugging | Structured logging; `print()` banned by lint rule |
| No tests | Quality gate: coverage must not decrease; PRs require tests |
| Hardcoded API URLs in frontend | Environment-based config; `api.js` abstraction layer |
| Single God Component (`App.js`) | Component classification rules; file size limits |
| Two competing API layers | Remove legacy `frontend/api.js`; single `src/services/api.js` |

---

## Appendix A: Quick Reference — Do / Don't Tables

### Formatting & Linting

| Do ✅ | Don't ❌ |
|-------|----------|
| Use the formatter's output as-is | Override formatter rules per-file |
| Run linter before committing | Commit with lint warnings and "fix later" |
| Treat Error-level lint failures as build failures | Disable lint rules inline without justification |
| Review Warning-level issues within the sprint | Ignore warnings indefinitely |

### Type Safety

| Do ✅ | Don't ❌ |
|-------|----------|
| Annotate every function signature | Leave return types implicit |
| Use Pydantic models for all API I/O | Pass raw `dict` through the stack |
| Use domain models in service and repository layers | Use DTOs as domain objects |
| Generate frontend types from OpenAPI | Manually duplicate types between frontend and backend |

### Testing

| Do ✅ | Don't ❌ |
|-------|----------|
| Use factories for test data | Inline magic values in every test |
| Isolate tests with fresh state | Share mutable state between tests |
| Mock external dependencies | Call real external services in unit tests |
| Name tests descriptively | Name tests `test_1`, `test_2`, `test_3` |
| Write the regression test before fixing the bug | Fix the bug and hope it doesn't recur |

### Refactoring

| Do ✅ | Don't ❌ |
|-------|----------|
| Refactor in small, testable increments | Rewrite entire modules in one PR |
| Separate refactoring commits from feature commits | Mix refactoring with behavior changes |
| Verify tests pass before AND after refactoring | Refactor code that has no test coverage |
| Track technical debt in tickets | Pretend tech debt doesn't exist |

### Code Review

| Do ✅ | Don't ❌ |
|-------|----------|
| Use severity labels on comments | Leave ambiguous comments without priority |
| Focus on design, correctness, and business logic | Comment on formatting (that's the formatter's job) |
| Approve PRs within 24 hours | Let PRs sit for days without review |
| Celebrate good code with praise comments | Only leave negative feedback |

---

*This document is the official Track 2 reference. It is a living document and should be updated as the team matures and the system evolves. All team members are expected to read, understand, and follow these standards.*

*Next Track: Track 3 — Implementation (filling in placeholder files according to Track 1 architecture and Track 2 quality standards).*
