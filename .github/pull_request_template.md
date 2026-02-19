# Pull Request

## Description

<!-- Summarize the change and link any related issues. -->

## Type of Change

- [ ] 🐛 Bug fix (non-breaking change which fixes an issue)
- [ ] ✨ New feature (non-breaking change which adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to change)
- [ ] 📝 Documentation update
- [ ] ♻️ Refactoring (no functional changes)
- [ ] 🧪 Test-only change

---

## Architecture Checklist

- [ ] Follows layered architecture: Router → Service → Repository → Domain
- [ ] No layer skipping (e.g., endpoint does NOT call repository directly)
- [ ] New dependencies flow inward (domain has zero infrastructure imports)
- [ ] Frontend components follow classification: UI / Smart / Layout

## Correctness Checklist

- [ ] All new functions have type annotations (Python) or TypeScript types
- [ ] Domain models validate invariants in constructors
- [ ] Edge cases handled (empty lists, None/null, boundary values)
- [ ] No hardcoded secrets, URLs, or credentials

## Testing Checklist

- [ ] Unit tests added for new business logic (domain models, services)
- [ ] Integration tests added for new API endpoints
- [ ] Tests use factories — no magic literals
- [ ] All tests pass locally (`pytest --tb=short`)
- [ ] Branch coverage ≥ 80%

## Security Checklist

- [ ] No SQL string concatenation — parameterized queries only
- [ ] User input validated at API boundary via DTOs
- [ ] No sensitive data logged or returned in error responses
- [ ] Auth/authz enforced via dependency injection

## Quality Checklist

- [ ] `ruff check .` passes with zero warnings
- [ ] `ruff format --check .` reports no changes needed
- [ ] `mypy backend/ --strict` passes
- [ ] Frontend: `npx eslint .` passes
- [ ] No `# type: ignore` without justification comment
- [ ] No `TODO` / `FIXME` without a linked issue number

---

## Screenshots (if UI change)

<!-- Attach before/after screenshots if applicable. -->

## Notes for Reviewers

<!-- Anything reviewers should pay extra attention to. -->
