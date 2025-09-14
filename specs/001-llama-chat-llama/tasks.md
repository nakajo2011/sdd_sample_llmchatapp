# タスク: シンプルなLlamaチャットアプリケーション (FastHTML)

**入力**: `/specs/001-llama-chat-llama/`の設計ドキュメント
**前提条件**: plan.md, research.md, data-model.md, contracts/api-spec.yaml, quickstart.md

## 実行フロー (main)
```
1. フィーチャーディレクトリからplan.mdを読み込み
   → ✓ FastHTML統合フレームワーク、7段階インクリメンタル開発
2. 設計ドキュメントを読み込み:
   → data-model.md: 2つのエンティティ (ServerSettings, ChatMessage)
   → contracts/api-spec.yaml: REST APIエンドポイント
   → quickstart.md: ユーザージャーニー検証シナリオ
3. 段階別にタスクを生成:
   → Stage 1: Docker環境セットアップ
   → Stage 2: ナビゲーション付き静的Webサイト
   → Stage 3: エコーチャット機能
   → Stage 4: AlembicによるAI統合
   → Stage 5: システムプロンプトカスタマイズ
   → Stage 6: マルチモデル選択
   → Stage 7: HTMXによる永続チャット
4. TDD原則の適用:
   → 実装前にテスト (RED-GREEN-REFACTOR)
   → 段階完了レビューが必須
   → 各段階で動作するアプリケーション
5. 依存関係に従ってタスクを順番に番号付け
6. 並列実行可能なタスクに[P]マークを付与
```

## 形式: `[ID] [P?] 説明`
- **[P]**: 並列実行可能 (異なるファイル、依存関係なし)
- **段階レビュー**: 各段階完了後に必須レビュー
- すべてのパスはリポジトリルートからの相対パス

## 段階別TDD実装

### Stage 1: Docker開発環境 (1時間)
**目標**: FastHTML Hello WorldのDocker Compose環境を動作させる

- [ ] T001 `docker-compose.yml`にPython 3.11とPostgreSQLサービスを含むDocker Compose設定を作成
- [ ] T002 ホットリロード対応のFastHTMLアプリケーション用Dockerfileを作成
- [ ] T003 [P] 基本的なFastHTMLアプリ構造を作成: Hello Worldルート付きの`src/app.py`
- [ ] T004 [P] `.env`と`docker-compose.yml`でデータベース接続用の環境変数を設定
- [ ] T005 FastHTML、SQLAlchemy、httpx、psycopg2-binaryの依存関係を含む`requirements.txt`を作成
- [ ] T006 手動検証: `docker compose up`が正常に起動し、localhost:8000でスタイル付きHello Worldページが表示される

**Stage 1 レビュー**: ✅ Stage 2に進む前に完全なDocker環境の動作を確認

### Stage 2: 静的Webサイト (2時間)
**目標**: スタイル付きUIモックアップを持つ2ページナビゲーション

- [ ] T007 **[RED]** `tests/test_routes.py`にルートテストを記述: ルートリダイレクト、チャットページ、管理ページナビゲーション
- [ ] T008 **[GREEN]** `src/routes.py`で静的ルートを実装: `/`, `/chat`, `/admin`でナビゲーションリンク付き
- [ ] T009 **[GREEN]** `src/components.py`でFastHTMLコンポーネントを作成: Tailwind CSS付きChatPageMockup、AdminPageMockup
- [ ] T010 **[RED]** HTML検証テストを記述: 必要な要素（入力フィールド、ボタン、ナビゲーション）をチェック
- [ ] T011 **[GREEN]** `src/app.py`のメインアプリを更新してルートを含め、静的ページを提供
- [ ] T012 **[REFACTOR]** コンポーネント構造とスタイリングを整理し、すべてのテストが通ることを確認

**Stage 2 レビュー**: ✅ Stage 3に進む前にナビゲーションとUIモックアップが正しく表示されることを確認

### Stage 3: エコーチャットアプリ (2時間)
**目標**: エコー応答による動作するフォーム送信（永続化なし）

- [ ] T013 **[RED]** `tests/test_chat.py`でチャットフォームテストを記述: POSTメッセージ送信、エコー応答、メッセージフォーマット
- [ ] T014 **[RED]** メッセージ表示テストを記述: ユーザー/AI メッセージフォーマット、時系列順序、フォームクリア
- [ ] T015 **[GREEN]** `src/routes.py`でチャットフォーム処理を実装: エコー機能付きPOST `/chat`
- [ ] T016 **[GREEN]** `src/components.py`でChatMessageコンポーネントを作成: 適切な👤/🤖フォーマット
- [ ] T017 **[GREEN]** ChatPageコンポーネントを更新して会話履歴表示とフォーム送信を処理
- [ ] T018 **[RED]** セッション永続化テストを記述: 複数メッセージ、ページリロードで履歴クリア
- [ ] T019 **[GREEN]** セッション内メッセージ保存を実装（データベースなし、メモリのみ）
- [ ] T020 **[REFACTOR]** チャットロジックを`src/services.py`に抽出し、テストカバレッジを維持

**Stage 3 レビュー**: ✅ Stage 4に進む前に適切なメッセージフォーマットでエコーチャットが動作することを確認

### Stage 4: 基本AIチャットアプリ (2時間)
**目標**: Ollama APIとPostgreSQLセットアップによる実際のAI統合

- [ ] T021 **[RED]** `tests/test_database.py`でAlembic初期化テストを記述: マイグレーションセットアップ、ServerSettingsテーブル作成
- [ ] T022 **[GREEN]** Alembic設定を初期化: `alembic init alembic`、ServerSettings用初期マイグレーション作成
- [ ] T023 **[RED]** `tests/test_models.py`でServerSettingsモデルテストを記述: CRUD操作、バリデーション
- [ ] T024 **[GREEN]** `src/models.py`でSQLAlchemyモデルを作成: endpoint_url列付きServerSettings
- [ ] T025 **[RED]** `tests/test_admin.py`で管理設定テストを記述: 設定保存/ロード、エンドポイントバリデーション
- [ ] T026 **[GREEN]** `src/routes.py`で管理ルートを実装: データベース永続化付きGET/POST `/admin`
- [ ] T027 **[GREEN]** `src/components.py`でAdminFormコンポーネントを作成: エンドポイントURL入力と保存機能
- [ ] T028 **[RED]** `tests/test_ollama.py`でOllama統合テストを記述: API接続、固定モデル呼び出し
- [ ] T029 **[GREEN]** `src/ollama_client.py`でOllamaクライアントを作成: llama3.2:3b使用のhttpxベースAPI呼び出し
- [ ] T030 **[GREEN]** チャットルートを更新して実際のAIを使用: エンドポイント設定チェック、Ollama API呼び出し
- [ ] T031 **[RED]** エラーハンドリングテストを記述: エンドポイント未設定、Ollama接続失敗
- [ ] T032 **[GREEN]** エラーハンドリングを実装: 設定未完了時の全画面エラー、接続エラーメッセージ
- [ ] T033 **[REFACTOR]** データベース操作を`src/database.py`に抽出し、インポートと構造を最適化

**Stage 4 レビュー**: ✅ Stage 5に進む前にエンドポイント設定による実際のAIチャットが動作することを確認

### Stage 5: システムプロンプトチャットアプリ (2時間)
**目標**: システムプロンプトによるカスタマイズ可能なAI動作

- [ ] T034 **[RED]** `tests/test_migrations.py`でデータベースマイグレーションテストを記述: system_prompt列追加
- [ ] T035 **[GREEN]** Alembicマイグレーション作成: ServerSettingsテーブルにsystem_prompt TEXT列追加
- [ ] T036 **[RED]** `tests/test_system_prompts.py`でシステムプロンプトテストを記述: 保存/ロード、空プロンプト処理
- [ ] T037 **[GREEN]** `src/models.py`でServerSettingsモデル更新: system_promptフィールド追加
- [ ] T038 **[GREEN]** `src/components.py`でAdminFormコンポーネント更新: システムプロンプトtextarea追加
- [ ] T039 **[RED]** 管理バリデーションテストを記述: エンドポイントURL必須、システムプロンプト任意
- [ ] T040 **[GREEN]** `src/routes.py`で管理ルート更新: 両フィールド一緒に保存、バリデーションロジック
- [ ] T041 **[RED]** AI動作テストを記述: 異なるシステムプロンプトで異なる応答生成
- [ ] T042 **[GREEN]** `src/ollama_client.py`でOllamaクライアント更新: API呼び出しにシステムプロンプト含める
- [ ] T043 **[GREEN]** チャット機能更新: 各メッセージでデータベースからシステムプロンプト読み取り
- [ ] T044 **[REFACTOR]** データベースクエリ最適化、即座のプロンプト反映確保

**Stage 5 レビュー**: ✅ Stage 6に進む前にシステムプロンプトがAI動作を変更することを確認

### Stage 6: マルチモデルチャットアプリ (2時間)
**目標**: llama3.2:3bとqwen3:8bのモデル選択

- [ ] T045 **[RED]** `tests/test_model_selection.py`でモデル選択マイグレーションテストを記述: selected_model列、デフォルト値
- [ ] T046 **[GREEN]** Alembicマイグレーション作成: デフォルト"llama3.2:3b"でselected_model VARCHAR(255)列追加
- [ ] T047 **[RED]** モデル選択テストを記述: ドロップダウン機能、バリデーション、永続化
- [ ] T048 **[GREEN]** `src/models.py`でServerSettingsモデル更新: selected_modelフィールド追加
- [ ] T049 **[GREEN]** `src/components.py`でAdminFormコンポーネント更新: モデル選択ドロップダウン追加（2オプション）
- [ ] T050 **[RED]** 管理バリデーションテストを記述: エンドポイントURLとモデル両方必須
- [ ] T051 **[GREEN]** `src/routes.py`で管理ルート更新: 3つのフィールドすべて一緒にバリデートして保存
- [ ] T052 **[RED]** モデル切り替えテストを記述: 即座のモデル変更反映、APIフォーマット
- [ ] T053 **[GREEN]** `src/ollama_client.py`でOllamaクライアント更新: データベースから動的モデル使用
- [ ] T054 **[GREEN]** チャット機能更新: 各メッセージで選択されたモデル読み取り（キャッシュなし）
- [ ] T055 **[RED]** エラーハンドリングテストを記述: Ollamaサーバーでモデル利用不可
- [ ] T056 **[GREEN]** モデルエラーハンドリング実装: 標準Ollamaエラーメッセージ表示
- [ ] T057 **[REFACTOR]** 管理フォームUX最適化、すべてのバリデーションが正しく動作することを確認

**Stage 6 レビュー**: ✅ Stage 7に進む前にモデル選択が動作しAI応答に影響することを確認

### Stage 7: 永続チャットアプリ (2-3時間)
**目標**: メッセージ永続化、HTMX、ページネーション付き完全PoC

- [ ] T058 **[RED]** `tests/test_chat_persistence.py`でChatMessageマイグレーションテストを記述: テーブル作成、スキーマバリデーション
- [ ] T059 **[GREEN]** Alembicマイグレーション作成: ChatMessageテーブル追加（user_input TEXT, ai_response TEXT, created_at TIMESTAMP）
- [ ] T060 **[RED]** `tests/test_models.py`でChatMessageモデルテストを記述: CRUD操作、タイムスタンプ処理
- [ ] T061 **[GREEN]** `src/models.py`でChatMessageモデル作成: 完全テーブル構造
- [ ] T062 **[RED]** メッセージ永続化テストを記述: AI応答成功後のみ保存、エラーハンドリング
- [ ] T063 **[GREEN]** `src/routes.py`でチャットルート更新: AI応答後にメッセージをデータベース保存
- [ ] T064 **[RED]** `tests/test_htmx.py`でHTMX統合テストを記述: 非同期フォーム送信、ローディングインジケーター
- [ ] T065 **[GREEN]** `src/components.py`でHTMXチャットフォーム実装: ローディング状態付き非ブロッキング送信
- [ ] T066 **[RED]** メッセージ表示テストを記述: 100メッセージ制限、時系列順序、リロード間の永続化
- [ ] T067 **[GREEN]** チャット表示更新: データベースから最新100メッセージロード、適切な順序
- [ ] T068 **[RED]** `tests/test_pagination.py`で管理ページネーションテストを記述: ページ当たり10メッセージ、ページナビゲーション
- [ ] T069 **[GREEN]** `src/components.py`でページネーションコンポーネント作成: 最古から開始の番号付きページ
- [ ] T070 **[GREEN]** `src/routes.py`で管理ページ更新: ページネーション付きメッセージ履歴セクション追加
- [ ] T071 **[RED]** 自動保存テストを記述: HTMXフォーム送信、視覚フィードバック、保存ボタンなし
- [ ] T072 **[GREEN]** `src/components.py`で管理自動保存実装: 入力完了時のHTMX、成功フィードバック付き
- [ ] T073 **[RED]** エラーハンドリングテストを記述: AIエラー時は保存せず、データベース失敗時もチャット継続
- [ ] T074 **[GREEN]** エラーハンドリング実装: 適切なエラー表示、失敗した交換を保存せずにチャット継続
- [ ] T075 **[REFACTOR]** 最終コード整理、すべてのデータベースクエリ最適化、すべてのテスト成功確保

**Stage 7 レビュー**: ✅ 完全なPoC機能を確認: 永続チャット、HTMX双方向性、管理ページネーション

## フェーズ 3.2: APIコントラクトテスト [P] (TDD)

- [ ] T076 [P] `tests/test_api_contracts.py`でGET `/api/settings`のAPIコントラクトテストを記述
- [ ] T077 [P] `tests/test_api_contracts.py`でPUT `/api/settings`のAPIコントラクトテストを記述
- [ ] T078 [P] `tests/test_api_contracts.py`でGET `/api/messages`のAPIコントラクトテストを記述
- [ ] T079 [P] `tests/test_api_contracts.py`でPOST `/api/chat`のAPIコントラクトテストを記述
- [ ] T080 [P] `tests/test_api_contracts.py`でGET `/api/status`のAPIコントラクトテストを記述

## フェーズ 3.3: 統合テスト [P] (TDD)

- [ ] T081 [P] `tests/test_integration.py`でquickstart.mdベースのエンドツーエンドユーザージャーニーテストを記述
- [ ] T082 [P] `tests/test_integration.py`で管理設定ワークフローテストを記述
- [ ] T083 [P] `tests/test_integration.py`で永続化付き完全チャットセッションテストを記述
- [ ] T084 [P] `tests/test_integration.py`でエラーシナリオテストを記述: Ollama停止、データベース問題

## フェーズ 3.4: 仕上げとパフォーマンス

- [ ] T085 [P] `tests/test_units.py`ですべてのユーティリティ関数の包括的単体テスト作成
- [ ] T086 [P] `tests/test_performance.py`でパフォーマンステスト: 100+メッセージロード時間、ページネーション効率
- [ ] T087 [P] セットアップ手順とDocker Compose使用法でREADME.md更新
- [ ] T088 [P] `docs/`ディレクトリに開発ドキュメント作成

## 依存関係と実行順序

```mermaid
graph TD
    T001 --> T002 --> T003 --> T004 --> T005 --> T006
    T006 --> T007 --> T008 --> T009 --> T010 --> T011 --> T012
    T012 --> T013 --> T014 --> T015 --> T016 --> T017 --> T018 --> T019 --> T020
    T020 --> T021 --> T022 --> T023 --> T024 --> T025 --> T026 --> T027 --> T028 --> T029 --> T030 --> T031 --> T032 --> T033
    T033 --> T034 --> T035 --> T036 --> T037 --> T038 --> T039 --> T040 --> T041 --> T042 --> T043 --> T044
    T044 --> T045 --> T046 --> T047 --> T048 --> T049 --> T050 --> T051 --> T052 --> T053 --> T054 --> T055 --> T056 --> T057
    T057 --> T058 --> T059 --> T060 --> T061 --> T062 --> T063 --> T064 --> T065 --> T066 --> T067 --> T068 --> T069 --> T070 --> T071 --> T072 --> T073 --> T074 --> T075
    T075 --> T076 & T077 & T078 & T079 & T080
    T080 --> T081 & T082 & T083 & T084
    T084 --> T085 & T086 & T087 & T088
```

## 並列実行例

### Stage完了後 (T075後):
```bash
# すべてのAPIコントラクトテストを並列実行
Task -c "GET /api/settingsのAPIコントラクトテストを記述" &
Task -c "PUT /api/settingsのAPIコントラクトテストを記述" &
Task -c "GET /api/messagesのAPIコントラクトテストを記述" &
Task -c "POST /api/chatのAPIコントラクトテストを記述" &
Task -c "GET /api/statusのAPIコントラクトテストを記述" &
wait

# すべての統合テストを並列実行
Task -c "quickstart.mdベースのエンドツーエンドユーザージャーニーテストを記述" &
Task -c "管理設定ワークフローテストを記述" &
Task -c "永続化付き完全チャットセッションテストを記述" &
Task -c "エラーシナリオテスト: Ollama停止、データベース問題を記述" &
wait
```

### 最終仕上げ (T084後):
```bash
# すべての仕上げタスクを並列実行
Task -c "すべてのユーティリティ関数の包括的単体テスト作成" &
Task -c "パフォーマンステスト: 100+メッセージロード時間、ページネーション効率" &
Task -c "セットアップ手順とDocker Compose使用法でREADME.md更新" &
Task -c "docs/ディレクトリに開発ドキュメント作成" &
wait
```

## 重要なTDD原則

1. **RED-GREEN-REFACTOR**: すべてのタスクはこのサイクルに厳密に従う
2. **テストファースト**: 失敗するテストなしに実装なし
3. **段階レビュー**: 各段階完了後の必須レビュー
4. **動作するアプリケーション**: 各段階でデプロイ可能なソフトウェア生成
5. **実際の依存関係**: テストで実際のPostgreSQLとOllamaを使用
6. **100%テスト成功**: 次のタスクに進む前にすべてのテストが成功

## 検証チェックリスト

- [ ] すべての7段階に完全なタスク分解がある
- [ ] 各段階で動作するアプリケーションが完成
- [ ] 全体を通してTDD原則が強制される
- [ ] 完了後の段階レビューが必須
- [ ] コントラクトテストがすべてのAPIエンドポイントをカバー
- [ ] 統合テストがユーザージャーニーシナリオをカバー
- [ ] エラーハンドリングが徹底的にテスト済み
- [ ] パフォーマンス要件が検証済み

---
*完全なFastHTML + Ollama + PostgreSQL PoCに結実する7段階インクリメンタルTDD開発用に生成されたタスク*