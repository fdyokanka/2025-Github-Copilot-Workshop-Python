# Pomodoro Web Application Architecture

## 1. Purpose & Scope
本ドキュメントは本プロジェクトにおけるポモドーロタイマー Web アプリのアーキテクチャ方針を示す。MVP から段階的拡張 (認証/リアルタイム/分析/PWA) を想定し、テスト容易性と保守性を最大化する。

## 2. High-Level Overview
- 技術スタック: Flask (Python) + HTML/CSS/Vanilla JS (後で SPA/WS 拡張可)
- アーキテクチャスタイル: Presentation / API / Domain / Persistence の疎結合構造。
- 初期同期戦略: クライアント主導でタイマー計測。セッション開始・終了イベントのみサーバ記録。後段で SSE/WebSocket に拡張可能。

## 3. Directory Structure (Planned)
```
/project-root
  app.py                    # Dev entrypoint (will delegate to create_app)
  config.py                 # Settings loader
  architecture.md           # This document
  requirements.txt          # Dependencies
  /pomodoro
    __init__.py             # create_app factory & DI wiring
    routes.py               # Flask Blueprint (HTML + API endpoints)
    services.py             # Domain service (Session lifecycle, stats)
    models.py               # ORM models or dataclasses for persistence
    repository.py           # Repository abstraction & implementations
    schemas.py              # Pydantic/Marshmallow schemas for I/O
    exceptions.py           # Domain-specific exception types
    clock.py                # Clock abstraction for testable time
    id_generator.py         # ID generation abstraction
    dto.py                  # Dataclasses (SessionDTO, DailyStatsDTO ...)
    phase_logic.py          # Pure functions for phase decision
  /domain (optional merge with pomodoro) 
  /templates
    base.html
    index.html              # Timer UI
    history.html            # Stats display
    settings.html           # Preferences
  /static
    /css/main.css
    /js/timer.js            # Countdown & state mgmt
    /js/api.js              # Fetch wrappers
    /js/settings.js
    /js/history.js
    /audio/alarm.mp3
    /img/favicon.png
  /tests
    test_services.py
    test_phase_logic.py
    test_repository.py
    test_routes.py
    test_contract_openapi.py
    test_integration_flow.py
  README.md
```

## 4. Domain Model
### Entities / DTOs
- PomodoroSession: `id`, `type (focus|short_break|long_break)`, `start_time`, `end_time`, `planned_duration_sec`, `status (active|completed|canceled)`
- DailyStatsDTO: `date`, `focus_seconds`, `completed_focus_count`, `break_seconds`, `long_break_count`
- PhaseDecisionDTO: `next_type`, `reason`, `is_long_break` (bool)

### Rules (Simplified)
- Focus セッション完了回数が設定閾値に達すると次は long_break。
- 中断 (canceled) セッションは統計上除外。
- 連続して同種休憩開始は不可 (active が break なら break start は 409)。

## 5. Services (Business Logic)
`PomodoroService` は副作用 (Repository, Clock, ID生成, Settings) を注入し以下を提供:
- `start_focus(minutes)` → 新規 focus session開始
- `start_break(short: bool)` → short / long break 開始判定
- `complete(session_id)` → 終了記録 (冪等)
- `cancel(session_id)` → 中断
- `active_session()` → 現在アクティブ取得
- `daily_stats(date)` → 集計
- `next_phase()` → 次のセッション種別提案 (phase_logic 関数活用)

Pure Functions (例: `decide_next_phase(sessions, settings)`) は `phase_logic.py` に分離し Hypothesis でプロパティテスト可能に。

## 6. Persistence Layer
### Repository Abstraction
`PomodoroRepository` (Protocol):
- `create_session(session: SessionDTO) -> SessionDTO`
- `update_session(session: SessionDTO) -> SessionDTO`
- `get_session(id: str) -> SessionDTO | None`
- `list_sessions(filters: SessionFilter) -> list[SessionDTO]`

初期実装: InMemoryRepository (テスト / 開発用)。
本番: SqlAlchemyRepository (SQLite→Postgres 拡張)。
DTO 変換で ORM 直接露出回避、テストでフェイク差し替え容易。

## 7. API Design
Base Path: `/api`
| Method | Path | Purpose | Notes |
|--------|------|---------|-------|
| POST | /session/focus | 集中開始 | body: {duration_minutes?} |
| POST | /session/break | 休憩開始 | body: {short: bool} |
| POST | /session/{id}/complete | 完了 | Idempotent |
| POST | /session/{id}/cancel | 中断 | |
| GET  | /session/active | アクティブ取得 | |
| GET  | /stats/daily?date=YYYY-MM-DD | 日次統計 | |
| GET  | /plan/next | 次フェーズ提案 | |

エラーレスポンス: `{error: code, message: str}`
Mapping:
- 400: Invalid input (Schema Validation)
- 404: Session not found
- 409: Conflict (already active session / illegal transition)

将来: `/stream/active` (SSE) もしくは WebSocket ルーム。

## 8. Frontend Architecture
### Timer State Separation
- `timerState` (pure object) + pure `computeRemaining()` + `updateState(previous, event)`.
- 副作用 (DOM操作 / API / Audio / Notifications) は adapter 関数に分離。
- Drift Sync: 定期的に `/session/active` をフェッチし `server_time` 差分補正。

### Assets / UX
- カラー: Focus (warm), Break (cool)
- ショートカット: F (Focus), B (Break), S (Stop/Complete)
- LocalStorage: user settings (durations, autoStartNext)

## 9. Cross-Cutting Concerns
### Time Abstraction
`ClockProtocol` → `SystemClock` / `FixedClock` / `AdvancingClock` (tests)。
### ID Generation
`IdGenerator` → `UUIDGenerator` / `FixedIdGenerator` (tests)。
### Settings
`Settings` dataclass: `focus_minutes_default`, `short_break_minutes`, `long_break_minutes`, `long_break_every_n_focus`.
### Logging
`LoggerProtocol` (default Python logging wrapper) → 重要イベント (start/complete/cancel) を構造化 JSON 出力。

## 10. Error Handling Strategy
Domain Exceptions -> Flask Error Handlers:
- `ActiveSessionExists` -> 409
- `SessionNotFound` -> 404
- `InvalidTransition` -> 409
- `ValidationError` (schema) -> 400
統一 JSON 形式でフロント契約を安定化。

## 11. Test Architecture
### Test Layers & Tools
| Layer | Focus | Tools |
|-------|-------|------|
| Pure Logic | phase decision, remaining time | pytest, hypothesis |
| Service | lifecycle, edge cases, exceptions | pytest, in-memory repo |
| Repository | CRUD, filters, transactions | pytest, tmp SQLite |
| API | status codes, JSON schema | pytest + flask client |
| Contract | OpenAPI snapshot | pytest |
| Integration | start→complete→stats flow | pytest |
| Frontend Unit | state transitions, time calc | Jest/Vitest |
| Frontend Integration | DOM updates | Testing Library |
| E2E | user flow | Playwright/Cypress |

### Key Testability Enhancements Implemented
1. Clock abstraction
2. Repository protocols & DTO separation
3. Pure phase/statistics functions
4. Idempotent completion logic
5. Domain exceptions for deterministic status mapping
6. Settings injection (no env coupling)
7. Unified remaining time function (Python & JS parity)
8. ID generator abstraction
9. Logging protocol for verifiable events
10. Property-based tests for boundary coverage

### Edge Cases Covered
- System clock rollback
- Session cancellation before completion
- Long break threshold boundary (N-1 vs N)
- Multiple rapid start requests (conflict)
- Network reconnection (idempotent completion)
- Zero duration session

## 12. Performance & Scalability Considerations
- Stats retrieval scoped by date range (avoid full table scans).
- Potential aggregation table for large histories.
- SSE/WebSocket only introduced if multi-client sync need arises.
- Prometheus `/metrics` endpoint (later) for monitoring counters (sessions_started, sessions_completed, focus_seconds_total).

## 13. Security Considerations
- CSRF: If forms introduced → CSRF token; for API + JSON + SameSite=Lax cookies/JWT avoid.
- Rate limiting: start endpoints (prevent spam) via simple in-memory or Redis (later).
- XSS: Jinja autoescape + sanitize user-provided settings.
- CSP: `script-src 'self'`.

## 14. Observability & Logging
- Structured JSON logs: event type, session_id, user_id (later), timestamp.
- Error logs include stack trace + correlation_id.
- Future: OpenTelemetry spans for session lifecycle.

## 15. Roadmap (Incremental)
1. Core domain DTO + Clock + InMemoryRepository + Service (TDD)
2. Flask API (focus/break/start/active/stats)
3. Frontend basic timer (local JS countdown + server persistence)
4. Stats page & settings persistence
5. Drift correction & idempotent completion
6. OpenAPI generation & contract tests
7. Authentication (Flask-Login or JWT) & user-specific sessions
8. SSE/WebSocket for real-time sync
9. PWA & push notifications
10. Advanced analytics / performance metrics

## 16. MVP Acceptance Criteria
- ユーザーが集中/休憩を開始・完了・中断できる
- リロード後もアクティブセッション復元
- 日次統計 (合計集中時間 & 完了集中数) 提示
- セッション完了時通知音 & (許可時) ブラウザ通知
- API が適切な HTTP ステータス/JSON エラー形式を返す

## 17. Future Enhancements
- Team/Shared rooms (WebSocket rooms)
- Mutation testing (mutmut) for logic robustness
- Property-based regression suite
- Pydantic → OpenAPI 自動生成 + CI diff check
- Materialized stats view for large dataset

## 18. Design Principles Summary
- Testability First: All externalities (time, IDs, persistence, settings) are injectable.
- Pure Core: Phase計算・統計は副作用なし。
- Idempotent Operations: 完了処理の再送許容。
- Evolutionary: 初期は最小構成 (REST + InMemory/SQLite) → 必要時のみリアルタイム化。
- Contract Stability: OpenAPI + snapshot tests でフロント影響最小化。

---
このアーキテクチャに基づき、次はドメイン層ファイル/テストスキャフォールドの作成へ進められる。追加・修正希望があれば記載してください。
