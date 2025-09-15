from fasthtml.common import *
from starlette.responses import RedirectResponse
from starlette.requests import Request
import re
from src.components import ChatPageWithMessages, AdminPageWithForm
from src.database import get_db_session
from src.models import ServerSettings
from src.services import process_ai_message

def setup_routes(rt):
    """ルート設定をセットアップ"""

    @rt("/")
    def get():
        """ルートパスからチャット画面へのリダイレクト"""
        return RedirectResponse(url="/chat", status_code=302)

    @rt("/chat")
    def chat(request: Request, sess, message: str = ""):
        """チャット画面 - GET/POSTの両方を処理"""
        # POSTリクエストの場合（メッセージが送信された場合）
        if request.method == "POST":

            user_message = message.strip() if message else ""

            # セッションからメッセージ履歴を取得
            current_messages = sess.get('messages', [])

            # AI処理をサービス層に委譲
            updated_messages = process_ai_message(user_message, current_messages)

            # セッションにメッセージを保存
            sess['messages'] = updated_messages

            return ChatPageWithMessages(updated_messages)

        # GETリクエストの場合
        else:
            # セッションからメッセージを取得
            messages = sess.get('messages', [])
            return ChatPageWithMessages(messages)

    @rt("/admin")
    def admin_page(request: Request, endpoint_url: str = "", system_prompt: str = "", selected_model: str = ""):
        """管理画面 - GET/POSTの両方を処理"""

        if request.method == "POST":
            # フォーム送信処理
            endpoint_url = endpoint_url.strip() if endpoint_url else ""
            # システムプロンプトはstripしない（改行やインデントを保持）
            system_prompt = system_prompt if system_prompt else ""
            selected_model = selected_model.strip() if selected_model else "llama3.2:3b"

            # バリデーション: エンドポイントURLとモデル選択は必須
            if not endpoint_url or not selected_model:
                # バリデーションエラー - 既存の値を保持してエラー表示
                return AdminPageWithForm(
                    current_endpoint_url=endpoint_url,
                    current_system_prompt=system_prompt,
                    current_selected_model=selected_model,
                    error_message="エンドポイントURLとモデル選択は必須です"
                )

            # バリデーション: エンドポイントURLの形式チェック
            url_pattern = r'^https?://.+$'
            if not re.match(url_pattern, endpoint_url):
                return AdminPageWithForm(
                    current_endpoint_url=endpoint_url,
                    current_system_prompt=system_prompt,
                    current_selected_model=selected_model,
                    error_message="有効なURL形式で入力してください（http://またはhttps://で始まる）"
                )

            session = get_db_session()
            try:
                # 既存の設定があるかチェック
                existing_settings = session.query(ServerSettings).first()

                if existing_settings:
                    # 更新（すべてのフィールドを一緒に更新）
                    existing_settings.endpoint_url = endpoint_url
                    existing_settings.system_prompt = system_prompt
                    existing_settings.selected_model = selected_model
                    session.commit()
                else:
                    # 新規作成（すべてのフィールドを一緒に保存）
                    new_settings = ServerSettings(
                        endpoint_url=endpoint_url,
                        system_prompt=system_prompt,
                        selected_model=selected_model
                    )
                    session.add(new_settings)
                    session.commit()

                # 成功メッセージ付きで管理画面を返す（保存した値をそのまま使用）
                return AdminPageWithForm(
                    current_endpoint_url=endpoint_url,
                    current_system_prompt=system_prompt,
                    current_selected_model=selected_model,
                    success_message="設定を保存しました"
                )

            except Exception as e:
                session.rollback()
                # エラーメッセージ付きで管理画面を返す
                return AdminPageWithForm(
                    current_endpoint_url=endpoint_url,
                    current_system_prompt=system_prompt,
                    current_selected_model=selected_model,
                    error_message=f"保存エラー: {str(e)}"
                )
            finally:
                session.close()

        else:
            # GET処理 - 現在の設定を取得して表示
            session = get_db_session()
            try:
                current_settings = session.query(ServerSettings).first()
                current_url = current_settings.endpoint_url if current_settings else ""
                current_prompt = current_settings.system_prompt if current_settings else ""
                current_model = current_settings.selected_model if current_settings else "llama3.2:3b"
                return AdminPageWithForm(
                    current_endpoint_url=current_url,
                    current_system_prompt=current_prompt,
                    current_selected_model=current_model
                )
            except Exception as e:
                return AdminPageWithForm(
                    current_endpoint_url="",
                    current_system_prompt="",
                    current_selected_model="llama3.2:3b",
                    error_message=f"設定読み込みエラー: {str(e)}"
                )
            finally:
                session.close()