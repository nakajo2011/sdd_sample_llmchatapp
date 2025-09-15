from fasthtml.common import *

def Navigation(active_page="chat"):
    """共通ナビゲーションコンポーネント - タブ風デザイン"""
    active_cls = "bg-blue-500 text-white shadow-md"
    inactive_cls = "text-gray-600 hover:text-gray-900 hover:bg-gray-100"

    return Nav(
        Div(
            A("💬 チャット", href="/chat",
              cls=f"px-6 py-3 rounded-lg font-medium transition-colors {'bg-blue-500 text-white shadow-md' if active_page == 'chat' else inactive_cls}"),
            A("⚙️ 管理", href="/admin",
              cls=f"px-6 py-3 rounded-lg font-medium transition-colors {'bg-blue-500 text-white shadow-md' if active_page == 'admin' else inactive_cls}"),
            cls="flex gap-3"
        ),
        cls="bg-white border-b border-gray-200 p-6"
    )

def BaseLayout(title, content, active_page="chat"):
    """共通のベースレイアウト"""
    return Html(
        Head(
            Title(title),
            Meta(charset="utf-8"),
            Meta(name="viewport", content="width=device-width, initial-scale=1"),
            Link(rel="stylesheet", href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css"),
            Script(src="https://unpkg.com/htmx.org@1.9.6"),
        ),
        Body(
            Navigation(active_page),
            content,
            cls="bg-gray-50 min-h-screen"
        )
    )

def ChatPageMockup():
    """Claude風のチャット画面レイアウト"""
    content = Div(
        # コンテンツ幅を制限するコンテナ
        Div(
            # メインコンテンツエリア
            Div(
                # チャット履歴エリア（Claude風）
                Div(
                    # プレースホルダーメッセージ
                    Div(
                        Div(
                            P("👋 こんにちは！Llama Chatへようこそ。", cls="text-gray-600 mb-2"),
                            P("メッセージを入力して会話を始めてください。", cls="text-gray-500 text-sm"),
                            cls="text-center p-8"
                        ),
                        cls="bg-white rounded-lg shadow-sm border border-gray-200"
                    ),
                    id="messages",
                    cls="flex-1 overflow-y-auto p-4 space-y-3"
                ),
                # 自動スクロール用のスクリプト
                Script(
                    "setTimeout(() => { const el = document.getElementById('messages'); if(el) el.scrollTop = el.scrollHeight; }, 100);"
                ),
                # フォーム送信時のローディング処理
                Script(
                    """
                    function handleSubmit(form) {
                        const submitBtn = document.getElementById('submit-btn');
                        const loadingIndicator = document.getElementById('loading-indicator');
                        const textarea = form.querySelector('textarea[name="message"]');

                        if (textarea.value.trim() === '') {
                            return false;
                        }

                        // ボタンを非有効化してローディング表示
                        submitBtn.style.display = 'none';
                        submitBtn.disabled = true;
                        loadingIndicator.classList.remove('hidden');

                        // テキストエリアを読み取り専用に
                        textarea.readOnly = true;
                    }
                    """
                ),

                # 入力エリア（より目立つデザイン）
                Div(
                    Form(
                        Div(
                            Textarea(
                                name="message",
                                placeholder="メッセージを入力してください...",
                                rows="3",
                                cls="w-full p-4 border-2 border-blue-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-base shadow-sm",
                                style="min-height: 100px; max-height: 200px;"
                            ),
                            Div(
                                Button(
                                    "🚀 送信",
                                    type="submit",
                                    id="submit-btn",
                                    cls="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-lg font-medium transition-all shadow-md hover:shadow-lg transform hover:-translate-y-0.5"
                                ),
                                # ローディングインジケーター（初期非表示）
                                Div(
                                    Div(cls="animate-spin rounded-full h-4 w-4 border-b-2 border-white"),
                                    "送信中...",
                                    id="loading-indicator",
                                    cls="hidden bg-gray-500 text-white px-8 py-3 rounded-lg font-medium flex items-center gap-2"
                                ),
                                cls="flex justify-end mt-3"
                            ),
                            cls="relative"
                        ),
                        method="post",
                        action="/chat",
                        cls="w-full",
                        onsubmit="handleSubmit(this); return true;"
                    ),
                    cls="border-t-2 border-blue-200 p-6 bg-gradient-to-b from-blue-50 to-white flex-shrink-0 shadow-lg"
                ),
                cls="flex flex-col bg-white rounded-lg shadow-md",
                style="height: calc(100vh - 140px);"  # ナビゲーション分を引いた高さ
            ),
            cls="w-4/5 mx-auto p-4"
        ),
        cls="flex flex-col"
    )

    return BaseLayout("💬 Llama Chat", content, "chat")

def AdminPageMockup():
    """管理画面プレースホルダー"""
    content = Div(
        Div(
            H1("⚙️ 管理画面", cls="text-3xl font-bold text-gray-800 mb-8"),

            Div(
                Div(
                    H2("🚧 準備中", cls="text-xl font-semibold text-orange-600 mb-4"),
                    P("管理機能は今後のステージで実装予定です", cls="text-gray-600 mb-6"),

                    Div(
                        P("✨ 実装予定機能:", cls="font-semibold text-gray-700 mb-3"),
                        Ul(
                            Li("🔗 Ollamaエンドポイント設定", cls="text-gray-600 mb-2 flex items-center"),
                            Li("🤖 AIモデル選択（llama3.2:3b, qwen3:8b）", cls="text-gray-600 mb-2 flex items-center"),
                            Li("💬 システムプロンプト設定", cls="text-gray-600 mb-2 flex items-center"),
                            Li("📝 チャット履歴管理", cls="text-gray-600 flex items-center"),
                            cls="space-y-2"
                        ),
                        cls="mb-6"
                    ),
                    cls="bg-orange-50 border border-orange-200 rounded-lg p-8"
                ),

                # 将来のコンポーネントのプレースホルダー
                Div(
                    H3("設定エリア", cls="text-lg font-medium text-gray-500 mb-4"),
                    Div(
                        P("ここに設定フォームが表示されます", cls="text-gray-400 italic text-center py-16"),
                        cls="border-2 border-dashed border-gray-300 rounded-lg bg-gray-50"
                    ),
                    cls="mt-8"
                ),

                cls="max-w-4xl mx-auto"
            ),
            cls="p-8"
        ),
        cls="min-h-screen"
    )

    return BaseLayout("⚙️ 管理画面 - Llama Chat", content, "admin")

def AdminPageWithForm(current_endpoint_url="", current_system_prompt="", current_selected_model="llama3.2:3b", success_message="", error_message=""):
    """データベース統合された管理画面"""
    content = Div(
        Div(
            H1("⚙️ 管理画面", cls="text-3xl font-bold text-gray-800 mb-8"),

            Div(
                # メッセージ表示
                *([Div(
                    P(success_message, cls="text-green-700 font-medium"),
                    cls="bg-green-50 border border-green-200 rounded-lg p-4 mb-6"
                )] if success_message else []),

                *([Div(
                    P(error_message, cls="text-red-700 font-medium"),
                    cls="bg-red-50 border border-red-200 rounded-lg p-4 mb-6"
                )] if error_message else []),

                # Ollama設定フォーム
                Div(
                    H2("🔗 Ollamaエンドポイント設定", cls="text-xl font-semibold text-gray-700 mb-4"),
                    Form(
                        Div(
                            Label("エンドポイントURL:", cls="block text-sm font-medium text-gray-700 mb-2"),
                            Input(
                                type="url",
                                name="endpoint_url",
                                value=current_endpoint_url if current_endpoint_url else "",
                                placeholder="http://localhost:11434",
                                cls="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                required=False
                            ),
                            cls="mb-4"
                        ),
                        # モデル選択ドロップダウン
                        Div(
                            Label("使用モデル:", cls="block text-sm font-medium text-gray-700 mb-2"),
                            Select(
                                Option("llama3.2:3b", value="llama3.2:3b", selected=(current_selected_model == "llama3.2:3b")),
                                Option("qwen3:8b", value="qwen3:8b", selected=(current_selected_model == "qwen3:8b")),
                                name="selected_model",
                                cls="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white",
                                required=False
                            ),
                            P("AIの応答に使用するモデルを選択してください", cls="text-sm text-gray-500 mt-1"),
                            cls="mb-4"
                        ),
                        # システムプロンプト設定フィールド
                        Div(
                            Label("システムプロンプト:", cls="block text-sm font-medium text-gray-700 mb-2"),
                            Textarea(
                                name="system_prompt",
                                value=current_system_prompt if current_system_prompt else "",
                                placeholder="AIの動作を制御するシステムプロンプトを入力してください...",
                                rows="6",
                                cls="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-vertical",
                                style="min-height: 120px;"
                            ),
                            P("空の場合はデフォルトの動作になります", cls="text-sm text-gray-500 mt-1"),
                            cls="mb-4"
                        ),
                        Div(
                            Button(
                                "設定を保存",
                                type="submit",
                                cls="bg-blue-500 hover:bg-blue-600 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-sm"
                            ),
                            cls="flex justify-start"
                        ),
                        method="post",
                        action="/admin",
                        cls="space-y-4"
                    ),
                    cls="bg-white border border-gray-200 rounded-lg p-6 shadow-sm"
                ),

                # 現在の設定表示
                Div(
                    H3("📋 現在の設定", cls="text-lg font-medium text-gray-700 mb-3"),
                    Div(
                        P("エンドポイントURL:", cls="text-sm font-medium text-gray-600"),
                        P(
                            current_endpoint_url if current_endpoint_url else "未設定",
                            cls="text-gray-900 font-mono bg-gray-50 p-2 rounded border mb-3"
                        ),
                        P("システムプロンプト:", cls="text-sm font-medium text-gray-600"),
                        P(
                            current_system_prompt if current_system_prompt else "未設定（デフォルト動作）",
                            cls="text-gray-900 bg-gray-50 p-2 rounded border whitespace-pre-wrap"
                        ),
                        cls="space-y-2"
                    ),
                    cls="bg-gray-50 border border-gray-200 rounded-lg p-4 mt-6"
                ),

                cls="max-w-4xl mx-auto"
            ),
            cls="p-8"
        ),
        cls="min-h-screen"
    )

    return BaseLayout("⚙️ 管理画面 - Llama Chat", content, "admin")

def ChatMessage(message):
    """個別のチャットメッセージコンポーネント"""
    if message["type"] == "user":
        # ユーザーメッセージ（右寄せ、青色系）
        return Div(
            Div(
                Div("👤", cls="text-lg mb-1"),
                Div(message["content"], cls="bg-blue-500 text-white p-3 rounded-lg max-w-md"),
                cls="flex flex-col items-end"
            ),
            cls="flex justify-end mb-4 user-message"
        )
    else:
        # AIメッセージ（左寄せ、グレー系）
        return Div(
            Div(
                Div("🤖", cls="text-lg mb-1"),
                Div(message["content"], cls="bg-gray-200 text-gray-800 p-3 rounded-lg max-w-md"),
                cls="flex flex-col items-start"
            ),
            cls="flex justify-start mb-4 ai-message"
        )

def ChatPageWithMessages(messages):
    """メッセージ履歴付きのチャット画面レイアウト"""
    content = Div(
        # コンテンツ幅を制限するコンテナ
        Div(
            # メインコンテンツエリア
            Div(
                # チャット履歴エリア（Claude風）
                Div(
                    # メッセージがない場合のプレースホルダー
                    *[ChatMessage(msg) for msg in messages] if messages else [
                        Div(
                            Div(
                                P("👋 こんにちは！Llama Chatへようこそ。", cls="text-gray-600 mb-2"),
                                P("メッセージを入力して会話を始めてください。", cls="text-gray-500 text-sm"),
                                cls="text-center p-8"
                            ),
                            cls="bg-white rounded-lg shadow-sm border border-gray-200"
                        )
                    ],
                    id="messages",
                    cls="flex-1 overflow-y-auto p-4 space-y-3"
                ),
                # 自動スクロール用のスクリプト
                Script(
                    "setTimeout(() => { const el = document.getElementById('messages'); if(el) el.scrollTop = el.scrollHeight; }, 100);"
                ),
                # フォーム送信時のローディング処理
                Script(
                    """
                    function handleSubmit(form) {
                        const submitBtn = document.getElementById('submit-btn');
                        const loadingIndicator = document.getElementById('loading-indicator');
                        const textarea = form.querySelector('textarea[name="message"]');

                        if (textarea.value.trim() === '') {
                            return false;
                        }

                        // ボタンを非有効化してローディング表示
                        submitBtn.style.display = 'none';
                        submitBtn.disabled = true;
                        loadingIndicator.classList.remove('hidden');

                        // テキストエリアを読み取り専用に
                        textarea.readOnly = true;
                    }
                    """
                ),

                # 入力エリア（より目立つデザイン）
                Div(
                    Form(
                        Div(
                            Textarea(
                                name="message",
                                placeholder="メッセージを入力してください...",
                                rows="3",
                                cls="w-full p-4 border-2 border-blue-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-base shadow-sm",
                                style="min-height: 100px; max-height: 200px;"
                            ),
                            Div(
                                Button(
                                    "🚀 送信",
                                    type="submit",
                                    id="submit-btn",
                                    cls="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-lg font-medium transition-all shadow-md hover:shadow-lg transform hover:-translate-y-0.5"
                                ),
                                # ローディングインジケーター（初期非表示）
                                Div(
                                    Div(cls="animate-spin rounded-full h-4 w-4 border-b-2 border-white"),
                                    "送信中...",
                                    id="loading-indicator",
                                    cls="hidden bg-gray-500 text-white px-8 py-3 rounded-lg font-medium flex items-center gap-2"
                                ),
                                cls="flex justify-end mt-3"
                            ),
                            cls="relative"
                        ),
                        method="post",
                        action="/chat",
                        cls="w-full",
                        onsubmit="handleSubmit(this); return true;"
                    ),
                    cls="border-t-2 border-blue-200 p-6 bg-gradient-to-b from-blue-50 to-white flex-shrink-0 shadow-lg"
                ),
                cls="flex flex-col bg-white rounded-lg shadow-md",
                style="height: calc(100vh - 140px);"  # ナビゲーション分を引いた高さ
            ),
            cls="w-4/5 mx-auto p-4"
        ),
        cls="flex flex-col"
    )

    return BaseLayout("💬 Llama Chat", content, "chat")