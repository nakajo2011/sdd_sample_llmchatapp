"""チャットサービス - ビジネスロジック層"""

import asyncio
from src.database import get_db_session
from src.models import ServerSettings, ChatMessage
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
    AI統合でメッセージを処理し、データベースに永続化

    Args:
        user_message: ユーザーが入力したメッセージ
        current_messages: 現在のメッセージ履歴

    Returns:
        更新されたメッセージ履歴
    """
    if not user_message:
        return current_messages

    messages = current_messages.copy()
    ai_response = ""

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
                ai_response = "Please configure Ollama endpoint in admin panel"
                _add_message(messages, "ai", ai_response)
            else:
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
                    ai_response = "Cannot connect to Ollama server"
                    _add_message(messages, "ai", ai_response)
                except OllamaAPIError as e:
                    ai_response = f"Ollama API error: {str(e)}"
                    _add_message(messages, "ai", ai_response)
                except Exception as e:
                    ai_response = f"Unexpected error: {str(e)}"
                    _add_message(messages, "ai", ai_response)

            # チャットメッセージをデータベースに保存
            if user_message and ai_response:
                try:
                    chat_message = ChatMessage(
                        user_input=user_message,
                        ai_response=ai_response
                    )
                    session.add(chat_message)
                    session.commit()
                except Exception as e:
                    # 永続化エラーはログに記録するが、チャット機能は継続
                    print(f"Failed to save chat message: {e}")

        finally:
            session.close()

    except Exception as e:
        # データベース接続エラー
        ai_response = f"Database error: {str(e)}"
        _add_message(messages, "ai", ai_response)

    return messages

def get_chat_history(limit: int = 10, offset: int = 0) -> list:
    """
    データベースからチャット履歴を取得

    Args:
        limit: 取得する件数
        offset: 取得開始位置

    Returns:
        チャット履歴のリスト
    """
    try:
        session = get_db_session()
        try:
            chat_messages = (
                session.query(ChatMessage)
                .order_by(ChatMessage.created_at.desc())
                .limit(limit)
                .offset(offset)
                .all()
            )

            # FastHTML用のメッセージ形式に変換
            history = []
            for msg in reversed(chat_messages):  # 時系列順に並び替え
                history.append({
                    "type": "user",
                    "content": msg.user_input,
                    "timestamp": msg.created_at.isoformat()
                })
                history.append({
                    "type": "ai",
                    "content": msg.ai_response,
                    "timestamp": msg.created_at.isoformat()
                })

            return history

        finally:
            session.close()

    except Exception as e:
        print(f"Failed to load chat history: {e}")
        return []

def get_total_chat_messages() -> int:
    """
    保存されているチャットメッセージの総数を取得

    Returns:
        チャットメッセージの総数
    """
    try:
        session = get_db_session()
        try:
            return session.query(ChatMessage).count()
        finally:
            session.close()
    except Exception as e:
        print(f"Failed to count chat messages: {e}")
        return 0