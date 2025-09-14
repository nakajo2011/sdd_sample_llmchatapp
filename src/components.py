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
            cls="bg-gray-50 h-screen overflow-hidden"
        )
    )

def ChatPageMockup():
    """Claude風のチャット画面レイアウト"""
    content = Div(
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
                    cls="bg-white rounded-lg shadow-sm border border-gray-200 mx-4"
                ),
                id="messages",
                cls="flex-1 overflow-y-auto p-2 space-y-3"
            ),

            # 入力エリア（Claude風）
            Div(
                Div(
                    Form(
                        Div(
                            Textarea(
                                name="message",
                                placeholder="メッセージを送信...",
                                rows="3",
                                cls="w-full p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm",
                                style="min-height: 80px; max-height: 200px;"
                            ),
                            Div(
                                Button(
                                    "送信",
                                    type="submit",
                                    cls="bg-blue-500 hover:bg-blue-600 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-sm"
                                ),
                                cls="flex justify-end mt-3"
                            ),
                            cls="relative"
                        ),
                        method="post",
                        action="/chat",
                        cls="w-full"
                    ),
                    cls="max-w-4xl mx-auto"
                ),
                cls="border-t border-gray-200 p-6 bg-white flex-shrink-0"
            ),
            cls="flex flex-col"
        ),
        cls="flex flex-col",
        style="height: calc(100vh - 120px);"  # ナビゲーション分を引いた高さ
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
                        cls="bg-white rounded-lg shadow-sm border border-gray-200 mx-4"
                    )
                ],
                id="messages",
                cls="flex-1 overflow-y-auto p-2 space-y-3"
            ),

            # 入力エリア（Claude風）
            Div(
                Div(
                    Form(
                        Div(
                            Textarea(
                                name="message",
                                placeholder="メッセージを送信...",
                                rows="3",
                                cls="w-full p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm",
                                style="min-height: 80px; max-height: 200px;"
                            ),
                            Div(
                                Button(
                                    "送信",
                                    type="submit",
                                    cls="bg-blue-500 hover:bg-blue-600 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-sm"
                                ),
                                cls="flex justify-end mt-3"
                            ),
                            cls="relative"
                        ),
                        method="post",
                        action="/chat",
                        cls="w-full"
                    ),
                    cls="max-w-4xl mx-auto"
                ),
                cls="border-t border-gray-200 p-6 bg-white flex-shrink-0"
            ),
            cls="flex flex-col"
        ),
        cls="flex flex-col",
        style="height: calc(100vh - 120px);"  # ナビゲーション分を引いた高さ
    )

    return BaseLayout("💬 Llama Chat", content, "chat")