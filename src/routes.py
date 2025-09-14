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
    def admin_page(request: Request, endpoint_url: str = ""):
        """管理画面 - GET/POSTの両方を処理"""
        from src.components import AdminPageWithForm
        from src.database import get_db_session
        from src.models import ServerSettings

        if request.method == "POST":
            # フォーム送信処理
            endpoint_url = endpoint_url.strip() if endpoint_url else ""

            session = get_db_session()
            try:
                # 既存の設定があるかチェック
                existing_settings = session.query(ServerSettings).first()

                if existing_settings:
                    # 更新
                    existing_settings.endpoint_url = endpoint_url if endpoint_url else None
                    session.commit()
                else:
                    # 新規作成
                    if endpoint_url:  # 空の場合は作成しない
                        new_settings = ServerSettings(endpoint_url=endpoint_url)
                        session.add(new_settings)
                        session.commit()

                # 成功メッセージ付きで管理画面を返す
                current_settings = session.query(ServerSettings).first()
                current_url = current_settings.endpoint_url if current_settings else ""
                return AdminPageWithForm(current_url, success_message="設定を保存しました")

            except Exception as e:
                session.rollback()
                # エラーメッセージ付きで管理画面を返す
                return AdminPageWithForm(endpoint_url, error_message=f"保存エラー: {str(e)}")
            finally:
                session.close()

        else:
            # GET処理 - 現在の設定を取得して表示
            session = get_db_session()
            try:
                current_settings = session.query(ServerSettings).first()
                current_url = current_settings.endpoint_url if current_settings else ""
                return AdminPageWithForm(current_url)
            except Exception as e:
                return AdminPageWithForm("", error_message=f"設定読み込みエラー: {str(e)}")
            finally:
                session.close()