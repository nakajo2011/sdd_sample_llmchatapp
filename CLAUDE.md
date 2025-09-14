# Claude設定

## 言語設定
- **コミュニケーション言語**: 日本語
- **すべてのやり取りは日本語で行う**

## プロジェクト情報
このプロジェクトではローカルLlamaサーバーと通信するシンプルなチャットアプリケーションを開発中です。

## 技術スタック
### バックエンド
- **フレームワーク**: FastAPI (Python 3.11)
- **データベース**: PostgreSQL + SQLAlchemy
- **HTTP クライアント**: httpx (Ollama API通信)
- **テスト**: pytest + pytest-asyncio

### フロントエンド
- **フレームワーク**: Plain HTML + Alpine.js
- **スタイリング**: Tailwind CSS (CDN)
- **構成**: サーバーサイドレンダリング

### インフラ
- **Ollama**: llama3.2:3b, qwen3:8b モデル
- **デプロイ**: ローカル開発環境

## プロジェクト構造
```
backend/
├── src/
│   ├── models.py        # SQLAlchemy モデル
│   ├── database.py      # DB 接続
│   ├── api.py          # FastAPI ルート
│   └── ollama_client.py # Ollama 統合
├── tests/              # pytest テスト
└── requirements.txt    # Python 依存関係

frontend/
├── admin.html          # 管理画面 (/admin)
├── chat.html           # チャット画面 (/chat)
└── app.js             # Alpine.js ロジック
```

## API エンドポイント
- **GET /api/settings** - 設定取得
- **PUT /api/settings** - 設定更新
- **GET /api/messages** - 全メッセージ履歴
- **GET /api/messages/recent** - 最新1000件
- **POST /api/chat** - チャット送信
- **GET /api/status** - Ollama接続状態

## 開発方針
- できるだけシンプルな構成
- 最小限のコード量（総計約350行目標）
- 認証機能不要
- TDD: テスト駆動開発
- 非同期処理（FastAPI + asyncpg）

## 現在のフェーズ
- [x] 仕様策定完了
- [x] 実装計画完了
- [ ] タスク生成 (/tasks コマンド待ち)
- [ ] 実装実行
- [ ] テスト・検証