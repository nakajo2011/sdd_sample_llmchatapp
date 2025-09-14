"""チャット機能のシステムプロンプト統合テスト"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.services import process_ai_message
from src.models import ServerSettings

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

@pytest.fixture
def clean_db():
    """テスト前後でデータベースをクリーンアップ"""
    try:
        engine = create_engine(TEST_DATABASE_URL)
        # テスト前のクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

        yield engine

        # テスト後のクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

    except Exception:
        pytest.skip("テスト用データベースに接続できません")

def test_chat_integration_uses_system_prompt_from_database():
    """チャット統合がデータベースからシステムプロンプトを使用することを確認"""
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    # データベースに設定を保存
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    test_prompt = "You are a helpful Python expert."
    test_endpoint = "http://test:11434"

    with SessionLocal() as session:
        # 既存設定をクリアして新しい設定を作成
        session.execute(text("DELETE FROM server_settings"))
        session.commit()

        settings = ServerSettings(
            endpoint_url=test_endpoint,
            system_prompt=test_prompt
        )
        session.add(settings)
        session.commit()

    # モックレスポンス
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "message": {
            "role": "assistant",
            "content": "I can help you with Python!"
        }
    }

    # OllamaClientのchatメソッドをモック
    with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
        # チャット統合機能をテスト
        messages = process_ai_message("Help me with Python", [])

        # AIレスポンスが追加されたことを確認
        assert len(messages) == 2
        assert messages[0]["type"] == "user"
        assert messages[0]["content"] == "Help me with Python"
        assert messages[1]["type"] == "ai"
        assert messages[1]["content"] == "I can help you with Python!"

        # システムプロンプトが正しく使用されたことを確認
        mock_post.assert_called_once()
        request_data = mock_post.call_args[1]["json"]
        assert request_data["messages"][0]["role"] == "system"
        assert request_data["messages"][0]["content"] == test_prompt

def test_chat_integration_with_empty_system_prompt():
    """空のシステムプロンプトでのチャット統合を確認"""
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    # データベースに設定を保存（空のシステムプロンプト）
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    test_endpoint = "http://test:11434"

    with SessionLocal() as session:
        # 既存設定をクリアして新しい設定を作成
        session.execute(text("DELETE FROM server_settings"))
        session.commit()

        settings = ServerSettings(
            endpoint_url=test_endpoint,
            system_prompt=""
        )
        session.add(settings)
        session.commit()

    # モックレスポンス
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "message": {
            "role": "assistant",
            "content": "Default response"
        }
    }

    with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
        messages = process_ai_message("Hello", [])

        # AIレスポンスが追加されたことを確認
        assert len(messages) == 2
        assert messages[1]["type"] == "ai"
        assert messages[1]["content"] == "Default response"

        # 空のシステムプロンプトが使用されたことを確認
        mock_post.assert_called_once()
        request_data = mock_post.call_args[1]["json"]
        assert request_data["messages"][0]["role"] == "system"
        assert request_data["messages"][0]["content"] == ""

def test_chat_integration_system_prompt_changes_take_effect_immediately():
    """システムプロンプト変更が即座に反映されることを確認"""
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    test_endpoint = "http://test:11434"

    # 最初の設定
    with SessionLocal() as session:
        session.execute(text("DELETE FROM server_settings"))
        session.commit()

        settings = ServerSettings(
            endpoint_url=test_endpoint,
            system_prompt="You are a Python expert."
        )
        session.add(settings)
        session.commit()

    mock_response1 = Mock()
    mock_response1.status_code = 200
    mock_response1.json.return_value = {
        "message": {"role": "assistant", "content": "Python help!"}
    }

    # 最初のチャット
    with patch('httpx.AsyncClient.post', return_value=mock_response1) as mock_post1:
        messages = process_ai_message("Test 1", [])
        request_data1 = mock_post1.call_args[1]["json"]
        assert request_data1["messages"][0]["content"] == "You are a Python expert."

    # システムプロンプトを変更
    with SessionLocal() as session:
        settings = session.query(ServerSettings).first()
        settings.system_prompt = "You are a JavaScript expert."
        session.commit()

    mock_response2 = Mock()
    mock_response2.status_code = 200
    mock_response2.json.return_value = {
        "message": {"role": "assistant", "content": "JavaScript help!"}
    }

    # 変更後のチャット
    with patch('httpx.AsyncClient.post', return_value=mock_response2) as mock_post2:
        messages = process_ai_message("Test 2", [])
        request_data2 = mock_post2.call_args[1]["json"]
        assert request_data2["messages"][0]["content"] == "You are a JavaScript expert."

def test_chat_integration_preserves_existing_error_handling():
    """既存のエラーハンドリングが保持されることを確認"""
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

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