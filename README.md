# 🦙 Llama Chat Application

FastHTML + PostgreSQL + Ollama を使用したAIチャットアプリケーション

## 特徴

- **完全統合**: FastHTML、PostgreSQL、OllamaをDocker Composeで一括管理
- **リアルAI**: Ollama経由でllama3.2:3bモデルと対話
- **永続化**: PostgreSQL + Alembicでの設定・履歴管理
- **簡単起動**: `docker compose up`一発で全システム稼働
- **Webベース**: ブラウザでアクセス可能なチャットUI

## 開発開始手順

### 1. 環境準備
```bash
# リポジトリをクローン
git clone <repository-url>
cd rag_sample

# Docker Desktop が起動していることを確認
docker --version
docker compose --version
```

### 2. 開発環境起動
```bash
# 全サービスをバックグラウンドで起動（初回は少し時間がかかります）
docker compose up -d

# サービス起動状況確認
docker compose ps

# 初回起動時のみ：データベースマイグレーション実行
docker compose exec app alembic upgrade head
```

### 3. アクセス確認
```bash
# ブラウザでアクセス
# http://localhost:8000 - チャット画面
# http://localhost:8000/admin - 管理画面

# ログ確認（問題発生時）
docker compose logs app
docker compose logs db
docker compose logs ollama
```

### 4. 開発完了時
```bash
# サービス停止
docker compose down

# データも含めて完全削除（必要時のみ）
docker compose down -v
```

## システム構成

- **アプリ**: FastHTML + Python 3.11
- **データベース**: PostgreSQL 15 + Alembic
- **AI**: Ollama + llama3.2:3b（自動インストール）
- **フロントエンド**: TailwindCSS + HTMX（JavaScript不要）

## 使い方

1. **初回セットアップ**: 管理画面（/admin）でOllamaエンドポイント設定
   - デフォルト: `http://ollama:11434`（Docker環境）
2. **チャット**: メイン画面（/chat）でAIと対話
3. **設定変更**: 管理画面で随時エンドポイント変更可能

## 開発状況

**✅ Stage 7 完了: 永続チャット機能**
- **永続メッセージ機能:**
  - ChatMessageテーブルによる全メッセージ永続化
  - データベースからの履歴自動ロード（50件制限）
  - 時系列順序でのメッセージ表示
  - HTMXによる非同期チャット体験
- **管理機能強化:**
  - 管理画面でのメッセージ履歴表示（20件/ページ）
  - ページネーション機能
  - メッセージ総数表示
- **エラーハンドリング:**
  - Ollama接続エラー時の適切なメッセージ表示
  - データベースエラーの適切な処理
  - すべてのエラーメッセージも永続化

**実装済み機能:**
- ✅ Stage 1: Docker開発環境
- ✅ Stage 2: 静的Webサイト（ナビゲーション）
- ✅ Stage 3: エコーチャット機能
- ✅ Stage 4: AI統合（Ollama + PostgreSQL）
- ✅ Stage 5: システムプロンプトカスタマイズ
- ✅ Stage 6: マルチモデル選択
- ✅ Stage 7: 永続チャット機能（HTMX統合）

**🎉 開発完了:**
全7ステージの実装が完了し、完全に動作するAIチャットアプリケーションが完成しました。

**⚠️ 重要な設計要件:**
- **ローディング機能の継続実装**: 今後の全ステージでメッセージ送信時のローディングアニメーション・ボタン無効化機能を維持すること

## 単体テスト実行方法

### 基本的なテスト実行
```bash
# 全テスト実行
docker compose exec app python -m pytest

# 詳細出力で実行
docker compose exec app python -m pytest -v

# 短縮出力で実行
docker compose exec app python -m pytest -q

# テスト結果のみ表示
docker compose exec app python -m pytest --tb=short
```

### 特定のテスト実行
```bash
# ファイル単位でテスト実行
docker compose exec app python -m pytest tests/test_routes.py

# クラス単位でテスト実行
docker compose exec app python -m pytest tests/test_routes.py::TestChatRoutes

# 関数単位でテスト実行
docker compose exec app python -m pytest tests/test_routes.py::TestChatRoutes::test_chat_page_loads

# パターンマッチでテスト実行
docker compose exec app python -m pytest -k "message_persistence"
```

### テストデバッグ
```bash
# 失敗時に詳細出力
docker compose exec app python -m pytest -v -s

# 最初の失敗で停止
docker compose exec app python -m pytest -x

# カバレッジ付きテスト実行（カバレッジツールがある場合）
docker compose exec app python -m pytest --cov=src

# ログ出力を確認しながらテスト実行
docker compose exec app python -m pytest -s --capture=no
```

### テスト環境の状態確認
```bash
# データベース接続確認
docker compose exec app python -c "from src.database import get_db_session; print('DB OK' if get_db_session() else 'DB NG')"

# Alembic migration状態確認
docker compose exec app alembic current

# テストデータベースクリーンアップ（必要時）
docker compose exec app python -c "
from sqlalchemy import create_engine, text
engine = create_engine('postgresql://llamachat:password123@db:5432/llamachat')
with engine.connect() as conn:
    conn.execute(text('DELETE FROM chat_messages'))
    conn.execute(text('DELETE FROM server_settings'))
    conn.commit()
print('Test data cleaned')
"
```

### 現在のテスト状況
- **総テスト数**: 165テスト
- **テスト通過率**: 100% (165/165)
- **スキップテスト**: 0件
- **TDD準拠**: 全ステージでRED-GREEN-REFACTORサイクル実施済み

## 技術スタック

- **Backend**: FastHTML, SQLAlchemy 2.0, Alembic
- **Database**: PostgreSQL 15
- **AI**: Ollama (llama3.2:3b)
- **Frontend**: TailwindCSS, HTMX
- **Testing**: pytest (165テストケース通過)
- **Infrastructure**: Docker Compose

## ライセンス

MIT License