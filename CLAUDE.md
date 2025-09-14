# Claude設定

## 言語設定
- **コミュニケーション言語**: 日本語
- **すべてのやり取りは日本語で行う**

## プロジェクト情報
このプロジェクトではローカルLlamaサーバーと通信するシンプルなチャットアプリケーションを開発中です。

## 技術スタック（更新版）
### 統合開発
- **フレームワーク**: FastHTML (Python 3.11) - フロント・バック統合
- **インタラクティビティ**: HTMX - JavaScript不要
- **データベース**: PostgreSQL + SQLAlchemy
- **HTTP クライアント**: httpx (Ollama API通信)
- **スタイリング**: Tailwind CSS (CDN)
- **テスト**: pytest + FastHTML test utilities

### インフラ
- **Ollama**: llama3.2:3b, qwen3:8b モデル
- **デプロイ**: ローカル開発環境

## プロジェクト構造（FastHTML版）
```
/home/nakajo/work/rag_sample/
├── app.py              # メインアプリケーション（約150行目標）
├── test_app.py         # テストファイル
├── requirements.txt    # Python依存関係
└── specs/             # 設計ドキュメント
    └── 001-llama-chat-llama/
```

## 開発方針
- **最小コード**: 単一ファイル、約150行を目標
- **段階的実装**: Stage1から順次開発
- **認証機能不要**: シンプル構成
- **TDD**: テスト駆動開発

## 現在のフェーズ
- [x] 仕様策定完了
- [x] 実装計画完了（FastHTML版）
- [ ] タスク生成 (/tasks コマンド待ち)
- [ ] 実装実行
- [ ] テスト・検証

## Git運用ルール 🔄

### 基本方針
**一つの指示 = 一つのコミット** の原則で、いつでも任意の状態に戻れるよう管理

### コミット戦略
1. **即座にコミット**: プロンプトの指示完了後、即座にコミット
2. **詳細なメッセージ**: 何を行ったかを明確に記述
3. **状態の保持**: 各段階の成果物を確実に保存
4. **ロールバック可能**: `git reset --hard <commit>` でいつでも復帰

### コミットタイミング例
- ✅ ファイル作成完了時
- ✅ 設定変更完了時
- ✅ テスト実行完了時
- ✅ 各Stageの実装完了時
- ✅ デバッグ・修正完了時
- ✅ ドキュメント更新完了時

### コミットメッセージ形式
```
<動作>: <簡潔な説明>

<詳細な説明（必要に応じて）>

🤖 Generated with Claude Code
Co-Authored-By: Claude <noreply@anthropic.com>
```

### 便利なGitコマンド
```bash
# 直前の状態に戻る
git reset --hard HEAD~1

# 特定のコミットに戻る
git reset --hard <commit-hash>

# コミット履歴確認
git log --oneline -10

# 現在の変更確認
git status
git diff
```

**この運用により、実験的な変更や間違いを恐れずに開発を進められます。**