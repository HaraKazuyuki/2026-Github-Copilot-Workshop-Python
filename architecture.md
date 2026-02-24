# Pomodoro Timer Web App Architecture

## 1. 目的と前提
- 本プロジェクトは Flask + HTML/CSS/JavaScript で Pomodoro タイマー Web アプリを実装する。
- UI モックに合わせつつ、まずは MVP を短期間で実装可能な構成を採用する。
- 体感レスポンスを重視し、タイマー進行はクライアント側で管理する。
- ユニットテストしやすい設計を初期段階から組み込む。

## 2. アーキテクチャ方針（結論）
### 2.1 全体方針
- **Client-Centric Timer**: タイマー本体はブラウザで動作。
- **Thin Flask Backend**: Flask は画面配信と JSON API を提供。
- **段階的永続化**: まず localStorage、次に Flask + SQLite。

### 2.2 なぜこの構成か
- タイマーの開始・停止・表示更新はクライアントに閉じる方が即時性が高い。
- バックエンドは設定と履歴の責務に絞ることで、実装と保守がシンプルになる。
- 機能拡張（分析、ユーザー認証、クラウド同期）時にも拡張しやすい。

## 3. レイヤ構成と責務分離

### 3.1 フロントエンド
- UI レイヤ
  - 画面描画（残り時間、モード表示、進捗、ボタン状態）
  - ユーザー入力（start / pause / resume / reset / mode change）
- アプリケーションレイヤ
  - タイマー状態機械（State Machine）
  - セッション遷移ルール（focus → short break、一定回数で long break）
  - 終了予定時刻ベースの時間計算
- インフラアダプタ
  - localStorage
  - Notification
  - Audio
  - Ticker（setInterval ラッパー）

### 3.2 バックエンド（Flask）
- プレゼンテーション
  - テンプレート配信（初期 HTML）
  - API ルーティング
- アプリケーションサービス
  - 設定取得/更新
  - セッション履歴登録/取得
- データアクセス
  - Repository 抽象
  - SQLite 実装

### 3.3 データ層（SQLite）
- settings テーブル
  - focus_minutes
  - short_break_minutes
  - long_break_minutes
  - long_break_interval
- sessions テーブル
  - started_at
  - ended_at
  - session_type（focus / short_break / long_break）
  - planned_seconds
  - actual_seconds
  - completed（bool）

## 4. タイマー状態機械（ドメイン）

### 4.1 状態
- idle
- focus
- short_break
- long_break
- paused
- completed

### 4.2 イベント
- START
- PAUSE
- RESUME
- TICK
- COMPLETE
- RESET
- SKIP
- SWITCH_MODE

### 4.3 設計ルール
- 状態遷移は純粋ロジックとして一箇所に集約する。
- 時間は「残秒の減算」ではなく「終了予定時刻との差分」で計算する。
- バックグラウンド復帰時や描画遅延があっても時間ズレを最小化する。

## 5. API 設計（最小構成）
- GET /api/settings
  - 設定取得
- PUT /api/settings
  - 設定更新
- POST /api/sessions
  - セッション結果保存
- GET /api/sessions?date=YYYY-MM-DD
  - 日次履歴・集計取得

### 5.1 API の責務境界
- ルート関数は入力検証と DTO 変換を担当。
- 業務ルールはサービス層に集約。
- DB 操作は Repository 経由のみ。

## 6. テスト容易性を高める改善点

### 6.1 フロントエンド
- タイマーロジックを UI から分離（render(state) と store/logic を分離）。
- setInterval 直接利用を避け、Ticker 抽象を使う。
- Notification/Audio/localStorage をアダプタ化しモック可能にする。

### 6.2 バックエンド
- Repository インターフェースで永続化実装を差し替え可能にする。
- Clock 抽象（now()）を導入して時刻依存を固定可能にする。
- サービス層を純ロジック寄りに保ち、Flask 依存を最小化する。

### 6.3 最低限のユニットテスト対象
- 状態遷移テスト（focus→break、long break 発火条件、pause/resume/reset）。
- 時間計算テスト（終了予定時刻方式、バックグラウンド復帰補正）。
- API バリデーションテスト（正常/異常/境界）。
- Repository 振る舞いテスト（SQLite 実装とインメモリ実装の同等性）。

## 7. 推奨ディレクトリ構成（例）

```text
.
├── app.py
├── pomodoro/
│   ├── __init__.py
│   ├── routes/
│   │   ├── pages.py
│   │   └── api.py
│   ├── services/
│   │   ├── settings_service.py
│   │   └── sessions_service.py
│   ├── domain/
│   │   ├── timer_state.py
│   │   └── timer_rules.py
│   ├── repositories/
│   │   ├── interfaces.py
│   │   ├── sqlite_repo.py
│   │   └── memory_repo.py
│   └── db/
│       └── schema.sql
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── app.js
│       ├── timer/
│       │   ├── stateMachine.js
│       │   ├── timerEngine.js
│       │   └── ticker.js
│       └── adapters/
│           ├── storageAdapter.js
│           ├── notificationAdapter.js
│           └── audioAdapter.js
└── tests/
    ├── backend/
    │   ├── test_services.py
    │   ├── test_api.py
    │   └── test_repositories.py
    └── frontend/
        ├── timer.stateMachine.test.js
        └── timer.engine.test.js
```

## 8. 実装ステップ（推奨順）
1. 静的 UI + フロントの状態機械でタイマー完成。
2. localStorage で設定と進捗を保持。
3. Flask API + SQLite で設定/履歴を永続化。
4. 日次集計、通知、効果音を追加。

## 9. 将来拡張を見据えた注意点
- 単一責務を崩さない（UI、ロジック、永続化、外部 API を混在させない）。
- タイマー制御は常に終了予定時刻ベースを維持。
- 仕様追加時は先に状態遷移表とテストケースを更新する。

---
この設計は、MVP の実装スピードと将来の保守性・テスト容易性のバランスを重視した提案である。
