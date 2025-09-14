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
    def chat(request: Request, sess, message: str = ""):
        """チャット画面 - GET/POSTの両方を処理"""
        from src.components import ChatPageWithMessages

        # POSTリクエストの場合（メッセージが送信された場合）
        if request.method == "POST":
            from src.services import process_echo_message

            user_message = message.strip() if message else ""

            # セッションからメッセージ履歴を取得
            current_messages = sess.get('messages', [])

            # エコー処理をサービス層に委譲
            updated_messages = process_echo_message(user_message, current_messages)

            # セッションにメッセージを保存
            sess['messages'] = updated_messages

            return ChatPageWithMessages(updated_messages)

        # GETリクエストの場合
        else:
            # セッションからメッセージを取得
            messages = sess.get('messages', [])
            return ChatPageWithMessages(messages)

    @rt("/admin")
    def get():
        """管理画面 - プレースホルダー"""
        from src.components import AdminPageMockup
        return AdminPageMockup()