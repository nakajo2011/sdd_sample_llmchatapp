import pytest
from fasthtml.common import *
from src.app import app
from starlette.testclient import TestClient

@pytest.fixture
def client():
    """テスト用のFastHTMLクライアントを作成"""
    return TestClient(app)

def test_chat_page_has_required_elements(client):
    """チャットページに必要なHTML要素が存在することを確認"""
    response = client.get("/chat")
    content = response.content.decode()

    # メッセージ履歴エリア
    assert 'id="messages"' in content

    # メッセージ入力フォーム
    assert 'name="message"' in content
    assert 'placeholder' in content

    # 送信ボタン
    assert 'type="submit"' in content or 'button' in content.lower()

    # ナビゲーションリンク（管理画面へ）
    assert '/admin' in content
    assert ('管理' in content or 'admin' in content.lower())

def test_admin_page_has_required_elements(client):
    """管理ページに必要なHTML要素が存在することを確認"""
    response = client.get("/admin")
    content = response.content.decode()

    # ナビゲーションリンク（チャット画面へ）
    assert '/chat' in content
    assert ('チャット' in content or 'chat' in content.lower())

    # 管理画面のプレースホルダーコンテンツ
    assert ('管理' in content or 'admin' in content.lower())

def test_chat_form_structure(client):
    """チャット画面のフォーム構造を詳細確認"""
    response = client.get("/chat")
    content = response.content.decode()

    # フォームのメソッドとアクション
    assert 'method="post"' in content
    assert 'action="/chat"' in content

    # テキストエリアまたは入力フィールド
    assert ('textarea' in content.lower() or 'input' in content.lower())

def test_navigation_consistency(client):
    """両ページのナビゲーションの一貫性を確認"""
    # チャットページ
    chat_response = client.get("/chat")
    chat_content = chat_response.content.decode()

    # 管理ページ
    admin_response = client.get("/admin")
    admin_content = admin_response.content.decode()

    # 両ページにナビゲーションリンクが存在
    assert '/admin' in chat_content
    assert '/chat' in admin_content

def test_responsive_design_classes(client):
    """レスポンシブデザインのTailwind CSSクラスが適用されていることを確認"""
    response = client.get("/chat")
    content = response.content.decode()

    # 基本的なTailwind CSSクラスの存在確認
    tailwind_classes = ['flex', 'p-', 'bg-', 'text-', 'border', 'rounded']
    for cls in tailwind_classes:
        assert cls in content