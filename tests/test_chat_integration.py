"""チャット機能のシステムプロンプト統合ビジネスロジックテスト"""
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.services import process_ai_message
from src.models import ServerSettings

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

def test_chat_integration_preserves_existing_error_handling():
    """既存のエラーハンドリングが保持されることを確認"""
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    # エンドポイント未設定の場合
    with SessionLocal() as session:
        session.execute(text("DELETE FROM server_settings"))
        session.commit()

    messages = process_ai_message("Test message", [])

    # エラーメッセージが適切に返される
    assert len(messages) == 2
    assert messages[0]["type"] == "user"
    assert messages[1]["type"] == "ai"
    assert "Please configure Ollama endpoint in admin panel" in messages[1]["content"]

def test_chat_integration_handles_empty_message():
    """空のメッセージに対する処理を確認"""
    messages = process_ai_message("", [])
    # 空のメッセージは処理されない（既存の動作を維持）
    assert messages == []

def test_chat_integration_preserves_message_format():
    """メッセージ形式が正しく保持されることを確認"""
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    # エンドポイント未設定でエラー応答をテスト
    with SessionLocal() as session:
        session.execute(text("DELETE FROM server_settings"))
        session.commit()

    initial_messages = [{"type": "user", "content": "Previous message", "timestamp": "before"}]
    result_messages = process_ai_message("New message", initial_messages)

    # メッセージ形式が保持される
    assert len(result_messages) == 3
    assert result_messages[0]["type"] == "user"
    assert result_messages[0]["content"] == "Previous message"
    assert result_messages[1]["type"] == "user"
    assert result_messages[1]["content"] == "New message"
    assert result_messages[2]["type"] == "ai"
    assert "timestamp" in result_messages[2]