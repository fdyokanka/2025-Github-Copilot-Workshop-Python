# フェーズ進行トラッキング (Issues 無効化対応)

GitHub Issues がこのリポジトリでは無効化されているため、`plan.md` に定義した Phase をここで進捗管理します。各 Phase を行ごとにチェックボックス化し、開始日/完了日/メモを残せる表形式を利用します。

## 進捗サマリ

| Phase | 説明 | 状態 | 開始日 | 完了日 | メモ |
|-------|------|------|--------|--------|------|
| 0 | 初期環境 / ベースセットアップ | [ ] | | | |
| 1 | ドメイン最小コア (Pure Logic / DTO / 抽象) | [ ] | | | |
| 2 | InMemory Repository + Service | [ ] | | | |
| 3 | Flask App Factory & 最初の API | [ ] | | | |
| 4 | フロント最小タイマー UI | [ ] | | | |
| 5 | 統計ページ & 設定ページ | [ ] | | | |
| 6 | Drift 補正 & 残り時間精度 | [ ] | | | |
| 7 | SqlAlchemy Repository & SQLite | [ ] | | | |
| 8 | OpenAPI 仕様 & Contract Test | [ ] | | | |
| 9 | 自動次フェーズ / UI強化 | [ ] | | | |
| 10 | 認証 (ユーザー別履歴) | [ ] | | | |
| 11 | リアルタイム (SSE/WebSocket) | [ ] | | | |
| 12 | 長期統計 & グラフ / キャッシュ | [ ] | | | |
| 13 | PWA & Push 通知 | [ ] | | | |
| 14 | タグ / メモ / 詳細分析 | [ ] | | | |
| 15 | セキュリティ / 観測性 / ハードニング | [ ] | | | |
| 16 | 品質強化 (Mutation / E2E / Accessibility) | [ ] | | | |

## 詳細タスク (抜粋)

### Phase 0
- requirements.txt 初期化
- app.py Hello World
- README 最低限更新
- (任意) pre-commit 設定
受入: `flask run` / `pytest` 基本成功

### Phase 1
- dto / clock / id_generator / exceptions / phase_logic 実装
- decide_next_phase 境界テスト
受入: long break 判定/remaining 計算正しい

### Phase 2
- repository.py + services.py
- daily_stats 集計
受入: 重複 start 例外 / complete 冪等 / stats 正確

### Phase 3
- create_app + API エンドポイント群
- エラーハンドラ JSON
受入: start→complete→stats の E2E

### Phase 4
- index.html / timer.js / api.js / CSS
- 通知 & LocalStorage (後追い)
受入: UI 操作でタイマー進行

... (以降は plan.md を参照)

更新手順:
1. フェーズ開始時に開始日記入
2. 完了時に状態を `[x]` に変更し完了日記入
3. 重要な設計判断や課題をメモ欄へ

> このファイルは Issues の代替。PR ごとに当該行を更新してください。
