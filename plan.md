# 段階的実装計画 (Pomodoro Web アプリ)

本ドキュメントはポモドーロタイマーアプリの段階的な実装フェーズを示し、各フェーズの目的・粒度・受入基準・テスト方針を整理したものです。1〜数日単位で完了できるスプリント的粒度を想定しています。

---
## Phase 0: 初期環境 / ベースセットアップ
**目的**: 最低限の開発・テスト環境を整備。
**粒度**:
- requirements.txt 作成 (Flask, pytest, hypothesis 等)
- app.py 仮エントリ (hello world)
- README 初期セットアップ手順
- pre-commit (任意, black/ruff)
**受入基準**:
- `flask run` が動作
- `pytest` 空テスト成功
**テスト**:
- ヘルスチェック 1 件

## Phase 1: ドメイン最小コア (Pure Logic / DTO / 抽象)
**目的**: 副作用のない純粋ロジック層を確立。
**粒度**:
- dto.py (SessionDTO, DailyStatsDTO, PhaseDecisionDTO)
- clock.py (ClockProtocol, SystemClock, FixedClock)
- id_generator.py (IdGeneratorProtocol, UUIDGenerator)
- exceptions.py (ActiveSessionExists, SessionNotFound, InvalidTransition)
- phase_logic.py (decide_next_phase, remaining_ms)
**受入基準**:
- 閾値境界で long break 判定が正しい
- remaining 計算の負/0/過剰ケースが期待通り
**テスト**:
- ユニット (純粋関数) + hypothesis (N-1, N, 0 duration)

## Phase 2: InMemory Repository + Service 層
**目的**: セッションライフサイクルを通せるビジネスロジック。
**粒度**:
- repository.py (Protocol + InMemoryRepository)
- services.py (start_focus, start_break, complete, cancel, active_session, daily_stats, next_phase)
- settings dataclass
**受入基準**:
- 重複 start で ActiveSessionExists
- complete が冪等
- daily_stats が正しい集計
**テスト**:
- サービスユニット (start→complete→stats)
- 例外ケース (重複開始 / 不正完了 / 中断)

## Phase 3: Flask App Factory & 最初の API
**目的**: 外部操作可能な最小 REST API。
**粒度**:
- __init__.py create_app
- routes.py 基本エンドポイント (focus/break/active/complete/stats/next)
- エラーハンドラ (例外→JSON)
**受入基準**:
- curlで end-to-end (start→complete→stats)
- 不正操作で JSON エラー
**テスト**:
- API テスト (200/404/409)
- Integration (start focus→complete→stats)

## Phase 4: フロント最小タイマー UI
**目的**: ブラウザで基本操作可能。
**粒度**:
- index.html (開始/休憩/完了/残り時間)
- static/js/api.js, timer.js
- 通知音 / ブラウザ通知
- LocalStorage (durations, long break interval)
**受入基準**:
- UI操作でタイマー進行 & 完了時通知
**テスト**:
- 手動検証 + 将来 Jest 導入方針

## Phase 5: 統計ページ & 設定ページ
**目的**: 日次統計とユーザー設定反映。
**粒度**:
- history.html / settings.html
- history.js / settings.js
**受入基準**:
- 日付切替で統計正しい
- 設定変更が次セッションに反映
**テスト**:
- API 日付差テスト
- 手動 UI 確認

## Phase 6: Drift 補正 & 残り時間精度
**目的**: スリープ/タブ非アクティブ復帰時ズレ軽減。
**粒度**:
- server_time フィールド応答追加
- timer.js に syncDrift()
**受入基準**:
- 人為的時計変更後再同期OK
**テスト**:
- Drift計算ユニット

## Phase 7: SqlAlchemy Repository & SQLite
**目的**: 永続化強化 & 履歴保持。
**粒度**:
- models.py SessionModel
- SqlAlchemyRepository
- Alembic (任意)
**受入基準**:
- 再起動後履歴保持
- InMemory結果と統計一致
**テスト**:
- CRUD / フィルタ parametrize

## Phase 8: OpenAPI 仕様 & Contract Test
**目的**: API 契約の安定化。
**粒度**:
- スキーマ生成 -> openapi.json
- Snapshot テスト
**受入基準**:
- 差分検出機能
**テスト**:
- JSON snapshot

## Phase 9: 自動次フェーズ / UI強化
**目的**: UX 改善。
**粒度**:
- 自動次フェーズ開始 (設定)
- Progress ring 表示
**受入基準**:
- 設定ONで完了→次自動開始
**テスト**:
- Progress計算ユニット

## Phase 10: 認証 (ユーザー別履歴)
**目的**: マルチユーザー対応。
**粒度**:
- ユーザモデル / login/logout
- user_id 紐付け
**受入基準**:
- ユーザー毎履歴分離
**テスト**:
- Auth flow / 統計分離

## Phase 11: リアルタイム (SSE/WebSocket)
**目的**: 多端末同期。
**粒度**:
- SSE `/stream/active` or WebSocket
**受入基準**:
- 別ブラウザで残り時間更新
**テスト**:
- 接続 & イベント受信

## Phase 12: 長期統計 & グラフ / キャッシュ
**目的**: 分析とパフォーマンス。
**粒度**:
- Range集計 API
- Redis キャッシュ
- グラフ UI
**受入基準**:
- 大量データ下応答良好
**テスト**:
- 集計正しさ / 簡易パフォーマンス

## Phase 13: PWA & Push 通知
**目的**: モバイル対応 / 背景通知。
**粒度**:
- manifest / service worker
- Push subscription
**受入基準**:
- インストール & 完了時 push
**テスト**:
- 手動 / スクリプト

## Phase 14: タグ / メモ / 詳細分析
**目的**: 作業分類。
**粒度**:
- Sessionタグ/メモフィールド
- フィルタ API / UI
**受入基準**:
- タグ別統計表示
**テスト**:
- フィルタ動作

## Phase 15: セキュリティ / 観測性 / ハードニング
**目的**: 安全性 & 運用品質。
**粒度**:
- レートリミット
- CSP / セキュリティヘッダ
- /metrics (Prometheus)
- 構造化ログ & tracing
**受入基準**:
- 速い連打制御
- メトリクス取得
**テスト**:
- レートリミットシミュレーション

## Phase 16: 品質強化 (Mutation / E2E / Accessibility)
**目的**: 回帰耐性 & 体験向上。
**粒度**:
- Mutation testing (mutmut)
- E2E (Playwright/Cypress)
- Accessibility (axe-core)
**受入基準**:
- Mutation kill率目標
- 主要フロー E2E 緑
- A11y重大違反 0
**テスト**:
- CI 自動化

---
## 粒度原則
- 1フェーズは明確な価値 + レビュー容易な差分。
- 抽象(Clock/Repo/Settings/ID)は早期確定。
- リアルタイム/高度分析はロジック安定後。
- 常に Pure Layer → Service → API → UI の順で追加。

## 共通チェックリスト (フェーズ完了時)
1. 新規/変更コードに対応テストあり
2. エッジケース 1 つ以上テスト
3. README / architecture.md / features.md 更新
4. 全テスト PASS
5. Lint/Format PASS

## ブランチ戦略
- `feature/phase-<n>-<slug>` でフェーズ開発
- PR: 対象フェーズ範囲 + ドキュメント更新
- main へはテスト緑 & レビュー >=1

## 初期集中フェーズ推奨
1. Phase 0 + 1 同一 PR
2. Phase 2 (サービス) でビジネスロジック固め
3. Phase 3 (API) → 4 (UI) で利用可能状態へ

## 次アクション
- Phase 0/1 のファイル生成 & テスト雛形に進むか確認。

---
End of plan.
