"""チャットサービス - ビジネスロジック層"""

def process_echo_message(user_message: str, current_messages: list) -> list:
    """
    エコー機能でメッセージを処理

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