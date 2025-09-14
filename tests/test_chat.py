import pytest
from fasthtml.common import *
from src.app import app
from starlette.testclient import TestClient

@pytest.fixture
def client():
    """テスト用のFastHTMLクライアントを作成"""
    return TestClient(app)

def test_post_chat_accepts_message(client):
    """POST /chat がメッセージを受け付けることを確認"""
    response = client.post("/chat", data={"message": "テストメッセージ"})
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")

def test_chat_echo_functionality(client):
    """チャットエコー機能 - 入力したメッセージがそのまま返されることを確認"""
    test_message = "こんにちは、テストです"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # ユーザーメッセージが表示されている
    assert test_message in content

    # エコー応答が表示されている（同じメッセージがAI応答として）
    assert content.count(test_message) >= 2  # ユーザー入力 + AI応答

def test_message_format_display(client):
    """メッセージが正しいフォーマット（👤/🤖）で表示されることを確認"""
    test_message = "フォーマットテスト"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # ユーザーアイコンの存在確認
    assert "👤" in content or "user" in content.lower()

    # AIアイコンの存在確認
    assert "🤖" in content or "ai" in content.lower() or "bot" in content.lower()

def test_form_clears_after_submission(client):
    """フォーム送信後にフォームがクリアされることを確認"""
    test_message = "フォームクリアテスト"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # フォームが存在するが、valueが設定されていない（空になっている）
    assert 'name="message"' in content
    assert f'value="{test_message}"' not in content

def test_empty_message_handling(client):
    """空のメッセージ送信時の処理を確認"""
    response = client.post("/chat", data={"message": ""})

    # 空メッセージでもエラーにならない
    assert response.status_code == 200

def test_long_message_handling(client):
    """長いメッセージの処理を確認"""
    long_message = "長いメッセージ" * 100  # 500文字程度
    response = client.post("/chat", data={"message": long_message})

    assert response.status_code == 200
    content = response.content.decode()
    assert long_message in content