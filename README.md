Python Workshop / Pomodoro Timer

## ワークショップリンク
https://moulongzhang.github.io/2025-Github-Copilot-Workshop/github-copilot-workshop/#0

## セットアップ
```
pip install -r requirements.txt
```

## 開発サーバ起動 (PowerShell)
```
python app.py
# あるいは
$env:FLASK_APP="app.py"; flask run
```

## ヘルスチェック
```
curl http://127.0.0.1:5000/health
```

## テスト実行
```
pytest -q
```

## 現在の構成 (Phase 1 完了)
- ドメイン抽象: pomodoro/dto.py, pomodoro/clock.py, pomodoro/id_generator.py
- 設定: pomodoro/settings.py
- フェーズ判定ロジック: pomodoro/phase_logic.py
- App factory: pomodoro/__init__.py
- テスト: tests/test_phase_logic.py

## 次ステップ (Phase 2)
Repository & Service 実装 / セッションライフサイクルテスト追加
\n+## API Endpoints (Phase 3)
| Method | Path | Purpose |
|--------|------|---------|
| POST | /api/session/focus | Start focus session |
| POST | /api/session/break | Start break (short by default) |
| POST | /api/session/{id}/complete | Complete active session (idempotent) |
| POST | /api/session/{id}/cancel | Cancel active session |
| GET  | /api/session/active | Active session & remaining seconds |
| GET  | /api/stats/daily | Daily stats (optional date param) |
| GET  | /api/plan/next | Next phase suggestion |
\n+## Frontend (Phase 4)
`templates/index.html` + `static/js/timer.js` にて基本操作が可能:
- 集中開始 / 休憩開始
- 完了 / キャンセル
- 残り時間カウントダウン (1秒 tick)
- 10秒毎サーバ同期 / 次フェーズ表示
\n+## 今後 (Phase 5 以降)
- 統計画面 / 設定画面追加
- Drift補正強化 / 長期履歴 DB 化
ワークショップの手順：https://moulongzhang.github.io/2025-Github-Copilot-Workshop/github-copilot-workshop/#0
