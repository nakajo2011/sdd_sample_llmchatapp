from fasthtml.common import *
from starlette.responses import RedirectResponse

def setup_routes(rt):
    """ルート設定をセットアップ"""

    @rt("/")
    def get():
        """ルートパスからチャット画面へのリダイレクト"""
        return RedirectResponse(url="/chat", status_code=302)

    @rt("/chat")
    def get():
        """チャット画面 - 一般的なClaude風のレイアウト"""
        from src.components import ChatPageMockup
        return ChatPageMockup()

    @rt("/admin")
    def get():
        """管理画面 - プレースホルダー"""
        from src.components import AdminPageMockup
        return AdminPageMockup()