from fasthtml.common import *
from starlette.responses import RedirectResponse
from starlette.requests import Request

def setup_routes(rt):
    """ルート設定をセットアップ"""

    @rt("/")
    def get():
        """ルートパスからチャット画面へのリダイレクト"""
        return RedirectResponse(url="/chat", status_code=302)

    @rt("/chat")
    def get(request: Request):
        """チャット画面 - 一般的なClaude風のレイアウト"""
        from src.components import ChatPageWithMessages
        # セッションからメッセージを取得（存在しなければ空リスト）
        messages = request.session.get("messages", [])
        return ChatPageWithMessages(messages)

    @rt("/chat")
    def post(request: Request):
        """チャットメッセージ送信処理（エコー機能）"""
        from src.components import ChatPageWithMessages
        import asyncio

        async def handle_chat():
            form = await request.form()
            user_message = form.get("message", "").strip()

            # セッションからメッセージ履歴を取得
            messages = request.session.get("messages", [])

            if user_message:
                # ユーザーメッセージを追加
                messages.append({
                    "type": "user",
                    "content": user_message,
                    "timestamp": "now"
                })

                # エコー応答を追加
                echo_response = user_message  # エコー機能：同じメッセージを返す
                messages.append({
                    "type": "ai",
                    "content": echo_response,
                    "timestamp": "now"
                })

            # セッションにメッセージを保存
            request.session["messages"] = messages

            return ChatPageWithMessages(messages)

        return asyncio.run(handle_chat())

    @rt("/admin")
    def get():
        """管理画面 - プレースホルダー"""
        from src.components import AdminPageMockup
        return AdminPageMockup()