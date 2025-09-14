# 🦙 Llama Chat Application

FastHTML + PostgreSQL + Ollama を使用したAIチャットアプリケーション

## 特徴

- **完全統合**: FastHTML、PostgreSQL、OllamaをDocker Composeで一括管理
- **リアルAI**: Ollama経由でllama3.2:3bモデルと対話
- **永続化**: PostgreSQL + Alembicでの設定・履歴管理
- **簡単起動**: `docker compose up`一発で全システム稼働
- **Webベース**: ブラウザでアクセス可能なチャットUI

## クイックスタート

```bash
# リポジトリをクローン
git clone <repository-url>
cd rag_sample

# 全サービスを起動（初回は少し時間がかかります）
docker compose up

# 初回起動時のみ：データベースマイグレーション実行
docker compose exec app alembic upgrade head

# ブラウザでアクセス
# http://localhost:8000 - チャット画面
# http://localhost:8000/admin - 管理画面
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

**✅ Stage 5 完了: システムプロンプトカスタマイズ**
- **システムプロンプト機能:**
  - データベースへのsystem_promptフィールド追加
  - 管理画面での統合フォーム（エンドポイント + システムプロンプト）
  - 空/NULL/長文システムプロンプト対応
  - 即座の反映（保存後すぐに次のメッセージから有効）
- **バリデーション強化:**
  - エンドポイントURL必須検証
  - URL形式チェック（http/https）
  - ユーザーフレンドリーなエラーメッセージ
- **Stage 4の全機能維持:**
  - Ollama API統合 + PostgreSQL永続化
  - UI/UX機能（レスポンシブ・自動スクロール・ローディング）

**実装済み機能:**
- ✅ Stage 1: Docker開発環境
- ✅ Stage 2: 静的Webサイト（ナビゲーション）
- ✅ Stage 3: エコーチャット機能
- ✅ Stage 4: AI統合（Ollama + PostgreSQL）
- ✅ Stage 5: システムプロンプトカスタマイズ

**今後の予定:**
- Stage 6: マルチモデル選択
- Stage 7: HTMXによる永続チャット

**⚠️ 重要な設計要件:**
- **ローディング機能の継続実装**: 今後の全ステージでメッセージ送信時のローディングアニメーション・ボタン無効化機能を維持すること

## 技術スタック

- **Backend**: FastHTML, SQLAlchemy 2.0, Alembic
- **Database**: PostgreSQL 15
- **AI**: Ollama (llama3.2:3b)
- **Frontend**: TailwindCSS, HTMX
- **Testing**: pytest (32テストケース通過)
- **Infrastructure**: Docker Compose

## ライセンス

MIT License