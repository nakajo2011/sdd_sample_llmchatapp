import pytest
from fasthtml.common import *
from src.app import app

@pytest.fixture
def client():
    """テスト用のFastHTMLクライアントを作成"""
    from starlette.testclient import TestClient
    return TestClient(app)

def test_root_redirects_to_chat(client):
    """ルートパス（/）がチャットページ（/chat）にリダイレクトされることを確認"""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/chat"

def test_chat_page_loads(client):
    """チャットページ（/chat）が正常にロードされることを確認"""
    response = client.get("/chat")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")

def test_admin_page_loads(client):
    """管理ページ（/admin）が正常にロードされることを確認"""
    response = client.get("/admin")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")

def test_chat_page_navigation(client):
    """チャットページに管理画面へのナビゲーションリンクがあることを確認"""
    response = client.get("/chat")
    content = response.content.decode()
    # 管理画面へのリンクが存在することを確認
    assert "/admin" in content
    assert "管理" in content or "Admin" in content

def test_admin_page_navigation(client):
    """管理ページにチャット画面へのナビゲーションリンクがあることを確認"""
    response = client.get("/admin")
    content = response.content.decode()
    # チャット画面へのリンクが存在することを確認
    assert "/chat" in content
    assert "チャット" in content or "Chat" in content

def test_root_redirect_follows_to_chat(client):
    """ルートパスからのリダイレクトに従ってチャットページが表示されることを確認"""
    response = client.get("/", follow_redirects=True)
    assert response.status_code == 200
    assert "/chat" in str(response.url)