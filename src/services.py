"""チャットサービス - ビジネスロジック層"""

import asyncio
from src.database import get_db_session
from src.models import ServerSettings
from src.ollama_client import create_client_from_settings, OllamaConnectionError, OllamaAPIError

def _add_message(messages: list, message_type: str, content: str) -> None:
    """メッセージリストにメッセージを追加するヘルパー関数"""
    messages.append({
        "type": message_type,
        "content": content,
        "timestamp": "now"
    })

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
    _add_message(messages, "user", user_message)

    # エコー応答を追加
    _add_message(messages, "ai", user_message)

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
    _add_message(messages, "user", user_message)

    # Ollama設定をチェックして応答を生成
    try:
        # データベースから設定を取得
        session = get_db_session()
        try:
            settings = session.query(ServerSettings).first()
            if not settings or not settings.endpoint_url:
                # エンドポイント未設定のエラーメッセージ
                _add_message(messages, "ai", "Please configure Ollama endpoint in admin panel")
                return messages

            # OllamaクライアントでAI応答を取得
            try:
                client = create_client_from_settings(settings)

                # 非同期処理を同期的に実行
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    ai_response = loop.run_until_complete(client.chat(user_message))
                    _add_message(messages, "ai", ai_response)
                finally:
                    loop.close()

            except OllamaConnectionError:
                _add_message(messages, "ai", "Cannot connect to Ollama server")
            except OllamaAPIError as e:
                _add_message(messages, "ai", f"Ollama API error: {str(e)}")
            except Exception as e:
                _add_message(messages, "ai", f"Unexpected error: {str(e)}")

        finally:
            session.close()

    except Exception as e:
        # データベース接続エラー
        _add_message(messages, "ai", f"Database error: {str(e)}")

    return messages