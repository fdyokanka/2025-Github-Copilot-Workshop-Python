# Features List: Pomodoro Web Application

This document enumerates all required and planned features for the Pomodoro timer application, grouped by categories. It serves as a backlog & reference for implementation sequencing and test coverage.

---
## 1. Categories
1. Backend (API / Domain / Persistence)
2. Frontend (UI / State / Interaction)
3. Cross-Cutting (Settings / Logging / Error / Security)
4. Non-Functional (Performance / Deployment / Observability)
5. Testing & Quality Assurance
6. Roadmap Extensions (Post-MVP / Advanced)

---
## 2. MVP Core Features (Must Have)
### Backend
- [ ] Focus session start API
- [ ] Break session start API (short / long via logic)
- [ ] Session completion API (idempotent)
- [ ] Session cancellation API
- [ ] Active session retrieval API
- [ ] Daily stats API (focus time, completed focus count, break time)
- [ ] Next phase decision API
- [ ] InMemoryRepository implementation
- [ ] Domain DTOs (SessionDTO, DailyStatsDTO, PhaseDecisionDTO)
- [ ] Clock abstraction (SystemClock)
- [ ] ID generator abstraction (UUIDGenerator)
- [ ] Phase decision pure function
- [ ] Settings dataclass (durations, long break threshold)
- [ ] Domain exceptions (ActiveSessionExists, SessionNotFound, InvalidTransition)

### Frontend
- [ ] Timer display (remaining time)
- [ ] Start focus button
- [ ] Start break button (auto short/long from API response)
- [ ] Complete / Cancel session controls
- [ ] Countdown logic (setInterval or rAF with drift correction base)
- [ ] Notification sound on completion
- [ ] Browser notification permission + trigger
- [ ] Daily stats panel
- [ ] LocalStorage for settings (focus/break durations, long break interval)
- [ ] Responsive basic layout

### Cross-Cutting
- [ ] Unified JSON error format
- [ ] Exception → HTTP status mapping (400/404/409)
- [ ] Basic structured logging (start/complete/cancel)
- [ ] App factory (create_app) with DI

### Non-Functional
- [ ] requirements.txt with core deps
- [ ] README basic setup & run instructions

### Testing
- [ ] Unit tests: phase decision logic
- [ ] Unit tests: service lifecycle (start→complete→stats)
- [ ] Unit tests: in-memory repository CRUD
- [ ] API tests: success + error cases
- [ ] Property-based test: long break threshold edge
- [ ] Integration test: full session flow
- [ ] Coverage reporting (baseline ≥70%)

---
## 3. Extended / Roadmap Features
### Backend Extensions
- [ ] SqlAlchemyRepository (SQLite → Postgres ready)
- [ ] OpenAPI spec auto-generation
- [ ] SSE endpoint for active session streaming
- [ ] WebSocket realtime updates
- [ ] User authentication (Flask-Login / JWT)
- [ ] User-specific preferences persistence
- [ ] Weekly / monthly stats API
- [ ] Tagging / notes for sessions
- [ ] Redis or cache layer for stats
- [ ] Aggregated stats table / materialized view

### Frontend Extensions
- [ ] Progress ring / bar visualization
- [ ] Auto-start next phase option
- [ ] History view with filters
- [ ] Long-term analytics charts
- [ ] PWA install & offline support
- [ ] Push notifications
- [ ] Theme toggle (light/dark)
- [ ] Enhanced accessibility (ARIA roles, keyboard shortcuts)
- [ ] Animated transitions
- [ ] i18n multi-language support

### Cross-Cutting Enhancements
- [ ] Structured JSON logging with correlation IDs
- [ ] Rate limiting (start endpoints)
- [ ] CSP & security headers hardening
- [ ] Feature flag system
- [ ] Settings persistence (DB) & API
- [ ] OpenTelemetry tracing integration

### Non-Functional Enhancements
- [ ] CI/CD pipeline (tests, lint, deploy)
- [ ] Docker containerization
- [ ] Prometheus / metrics endpoint
- [ ] Sentry (or similar) error tracking
- [ ] Performance load tests (k6 / Locust)

### Testing & Quality Extensions
- [ ] Mutation testing (mutmut)
- [ ] Frontend unit tests (state transitions)
- [ ] Frontend integration tests (DOM / UI flow)
- [ ] E2E tests (Playwright / Cypress)
- [ ] Contract tests (OpenAPI snapshot diff)
- [ ] Accessibility audits (axe-core)
- [ ] Security scans (Bandit, Dependabot)
- [ ] Load / stress tests

---
## 4. Dependencies & Abstractions Mapping
| Feature | Dependency / Abstraction |
|---------|--------------------------|
| Session lifecycle | Repository, Clock, ID, Settings |
| Long break decision | Phase logic + Settings |
| Stats aggregation | Repository list + pure aggregation functions |
| Realtime streaming | Active session + remaining time calculation |
| Auto-start next phase | Next phase decision API |
| PWA / Push | Service Worker + completion events |
| Auth | User entity + session user_id |
| History filtering | Repository query filters |
| Charts | Stats API extended range |
| Rate limiting | Endpoint wrapper / middleware |
| OpenAPI | Schemas + decorators |

---
## 5. Implementation Sequencing (Phased)
1. Core domain (DTO, Clock, ID, InMemoryRepository, phase logic, service)
2. Basic API endpoints (start, break, complete, cancel, active, stats, next-phase)
3. Frontend basic timer + API wiring + local settings
4. Drift correction & idempotent completion validation
5. SqlAlchemyRepository migration
6. Testing expansion (property, integration robustness)
7. OpenAPI spec + contract tests
8. Auto-start & UI enhancements (progress ring)
9. Authentication & user-specific stats
10. Realtime (SSE/WebSocket)
11. Advanced stats & charts
12. PWA + push notifications
13. Performance tuning & caching layer
14. Observability (metrics, tracing)
15. Security / hardening / rate limiting
16. Mutation / E2E / accessibility / load tests

---
## 6. Risk & Mitigation
| Risk | Mitigation |
|------|------------|
| Time drift | Clock abstraction + periodic server sync |
| Duplicate start requests | Active session check + 409 Conflict |
| Large stats queries | Pagination & aggregated tables later |
| Contract instability | OpenAPI snapshot tests phase 7+ |
| Realtime complexity | Defer until stable core logic (phase 10) |

---
## 7. Acceptance Criteria (MVP)
- Start / break / complete / cancel flows function end-to-end.
- Active session persists across reload.
- Daily stats accurate for focus & break time.
- Long break triggered after configured sequence.
- API returns consistent structured errors.
- Unit/API/integration tests pass with target coverage.

---
## 8. Change Management Notes
- All new domain logic should be pure & test-first.
- Introduce abstractions early (Clock/ID/Repository) to avoid refactoring cost.
- Defer heavy infra (WebSocket/Postgres) until functional correctness validated.

---
## 9. Next Step
If this backlog is accepted, proceed with Phase 1: Core domain scaffolding and initial unit tests.

---
End of features list.
