# 🦙 Simple Llama Chat Application

FastHTML + HTMX を使用したシンプルなOllamaチャットアプリケーション

## 特徴

- **最小コード**: 単一Pythonファイル（約150行）での実装
- **JavaScript不要**: HTMXによる宣言的インタラクティビティ
- **統合開発**: フロントエンドとバックエンドの分離なし
- **認証不要**: シンプルな構成
- **リアルタイム**: チャット履歴の自動更新

## 必要環境

- Python 3.11+
- PostgreSQL 12+
- Ollama サーバー
- 対応モデル: `llama3.2:3b`, `qwen3:8b`

## 現在のステータス

このプロジェクトは現在**計画フェーズ**にあります。

完了済み:
- ✅ 機能仕様 (`/specs/001-llama-chat-llama/spec.md`)
- ✅ 実装計画 (`/specs/001-llama-chat-llama/plan.md`)
- ✅ 技術調査 (`/specs/001-llama-chat-llama/research.md`)
- ✅ データモデル設計 (`/specs/001-llama-chat-llama/data-model.md`)
- ✅ API仕様 (`/specs/001-llama-chat-llama/contracts/api-spec.yaml`)

次のステップ:
- ⏳ `/tasks` コマンドでタスク生成
- ⏳ Stage1から段階的実装開始

## ライセンス

MIT License