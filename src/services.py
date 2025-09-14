"""チャットサービス - ビジネスロジック層"""

import asyncio
from src.database import get_db_session
from src.models import ServerSettings
from src.ollama_client import create_client_from_settings, OllamaConnectionError, OllamaAPIError

def process_echo_message(user_message: str, current_messages: list) -> list:
    """
    エコー機能でメッセージを処理（後方互換性のために保持）

    Args:
        user_message: ユーザーが入力したメッセージ
        current_messages: 現在のメッセージ履歴

    Returns:
        更新されたメッセージ履歴
    """
    if not user_message:
        return current_messages

    messages = current_messages.copy()

    # ユーザーメッセージを追加
    messages.append({
        "type": "user",
        "content": user_message,
        "timestamp": "now"
    })

    # エコー応答を追加
    echo_response = user_message
    messages.append({
        "type": "ai",
        "content": echo_response,
        "timestamp": "now"
    })

    return messages

def process_ai_message(user_message: str, current_messages: list) -> list:
    """
    AI統合でメッセージを処理

    Args:
        user_message: ユーザーが入力したメッセージ
        current_messages: 現在のメッセージ履歴

    Returns:
        更新されたメッセージ履歴
    """
    if not user_message:
        return current_messages

    messages = current_messages.copy()

    # ユーザーメッセージを追加
    messages.append({
        "type": "user",
        "content": user_message,
        "timestamp": "now"
    })

    # Ollama設定をチェックして応答を生成
    try:
        # データベースから設定を取得
        session = get_db_session()
        try:
            settings = session.query(ServerSettings).first()
            if not settings or not settings.endpoint_url:
                # エンドポイント未設定のエラーメッセージ
                error_message = "Please configure Ollama endpoint in admin panel"
                messages.append({
                    "type": "ai",
                    "content": error_message,
                    "timestamp": "now"
                })
                return messages

            # OllamaクライアントでAI応答を取得
            try:
                client = create_client_from_settings(settings)

                # 非同期処理を同期的に実行
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    ai_response = loop.run_until_complete(client.chat(user_message))
                    messages.append({
                        "type": "ai",
                        "content": ai_response,
                        "timestamp": "now"
                    })
                finally:
                    loop.close()

            except OllamaConnectionError:
                # 接続エラー
                error_message = "Cannot connect to Ollama server"
                messages.append({
                    "type": "ai",
                    "content": error_message,
                    "timestamp": "now"
                })
            except OllamaAPIError as e:
                # APIエラー
                error_message = f"Ollama API error: {str(e)}"
                messages.append({
                    "type": "ai",
                    "content": error_message,
                    "timestamp": "now"
                })
            except Exception as e:
                # その他のエラー
                error_message = f"Unexpected error: {str(e)}"
                messages.append({
                    "type": "ai",
                    "content": error_message,
                    "timestamp": "now"
                })

        finally:
            session.close()

    except Exception as e:
        # データベース接続エラー
        error_message = f"Database error: {str(e)}"
        messages.append({
            "type": "ai",
            "content": error_message,
            "timestamp": "now"
        })

    return messages