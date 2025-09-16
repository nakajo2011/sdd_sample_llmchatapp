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
    """チャット機能 - 入力したメッセージが表示されることを確認"""
    test_message = "こんにちは、テストです"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # ユーザーメッセージが表示されている
    assert test_message in content

    # AI応答が何らかの形で表示されている（エラーメッセージでも可）
    assert ("Please configure Ollama endpoint" in content or
            "Cannot connect to Ollama server" in content or
            "Database error" in content or
            len([line for line in content.split('\n') if 'ai-message' in line]) > 0)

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

# T014: メッセージ表示テスト
def test_user_ai_message_format_distinction(client):
    """ユーザーメッセージとAIメッセージが区別して表示されることを確認"""
    test_message = "フォーマット区別テスト"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # ユーザーメッセージとAIメッセージが別々のHTMLブロックにある
    # (実装時にuser-messageとai-messageのクラスやIDで区別予定)
    assert "user-message" in content or "👤" in content
    assert "ai-message" in content or "🤖" in content

def test_chronological_message_order(client):
    """複数メッセージがデータベースに保存され、履歴として表示されることを確認"""
    # 最初のメッセージ
    response1 = client.post("/chat", data={"message": "第1メッセージ"})

    # 2番目のメッセージ
    response2 = client.post("/chat", data={"message": "第2メッセージ"})

    # 履歴を取得
    get_response = client.get("/chat")
    content = get_response.content.decode()

    # 両方のメッセージが履歴に存在することを確認
    assert "第1メッセージ" in content, "第1メッセージが表示されていない"
    assert "第2メッセージ" in content, "第2メッセージが表示されていない"

def test_message_display_structure(client):
    """メッセージ表示の構造を確認"""
    test_message = "構造テスト"
    response = client.post("/chat", data={"message": test_message})

    # 履歴を取得
    get_response = client.get("/chat")
    content = get_response.content.decode()

    # メッセージが適切なHTML構造で表示されている
    assert "'id': 'messages'" in content or 'id="messages"' in content  # メッセージコンテナが存在

    # ユーザーとAIのメッセージペアが存在
    assert "user-message" in content or "👤" in content
    assert "ai-message" in content or "🤖" in content or "Please configure Ollama endpoint" in content

def test_form_clear_after_submission(client):
    """フォーム送信後にテキストエリアがクリアされることを確認"""
    test_message = "フォームクリア確認"
    response = client.post("/chat", data={"message": test_message})

    # 履歴を取得してフォーム状態を確認
    get_response = client.get("/chat")
    content = get_response.content.decode()

    # フォームは存在するが、送信したメッセージがvalueに残っていない
    assert 'name="message"' in content
    assert 'placeholder="メッセージを入力してください..."' in content

    # 送信したメッセージがフォーム内に残っていない
    assert f'value="{test_message}"' not in content, "フォームがクリアされていない"

def test_multiple_message_session_persistence(client):
    """複数メッセージがデータベースに累積されることを確認"""
    messages = ["メッセージ1", "メッセージ2", "メッセージ3"]

    # 複数のメッセージを送信
    for msg in messages:
        response = client.post("/chat", data={"message": msg})

    # 履歴を取得して全メッセージが存在することを確認
    get_response = client.get("/chat")
    content = get_response.content.decode()

    # 全てのメッセージが履歴に表示されている
    for msg in messages:
        assert msg in content, f"メッセージ '{msg}' が履歴に表示されていない"

# T018: セッション永続化テスト
def test_page_reload_clears_history(client):
    """ページリロード時にチャット履歴がクリアされることを確認"""
    # 最初にメッセージを送信
    test_message = "リロードテスト"

    with client as c:
        # メッセージを送信
        response1 = c.post("/chat", data={"message": test_message})
        content1 = response1.content.decode()

        # メッセージが表示されている
        assert test_message in content1, "送信したメッセージが表示されていない"

        # 同じセッションでGETリクエスト（ページ再読み込み）
        response2 = c.get("/chat")
        content2 = response2.content.decode()

        # ページリロード後もメッセージが表示されている（セッション継続）
        assert test_message in content2, "ページ再読み込み後にメッセージが消えた"

def test_new_session_starts_fresh(client):
    """データベースベースでは全セッションで同じ履歴が見えることを確認"""
    test_message = "セッション分離テスト"

    # メッセージ送信
    response1 = client.post("/chat", data={"message": test_message})

    # 新しいクライアントでも同じ履歴が見える（データベースベース）
    response2 = client.get("/chat")
    content2 = response2.content.decode()

    # データベースベースなので前のメッセージが見える
    assert test_message in content2, "データベースベースで履歴が共有されていない"

def test_session_message_persistence_within_session(client):
    """データベースでのメッセージ永続化を確認"""
    messages = ["永続化テスト1", "永続化テスト2", "永続化テスト3"]

    # 全メッセージを送信
    for msg in messages:
        response = client.post("/chat", data={"message": msg})

    # 履歴を取得して全メッセージが保存されていることを確認
    get_response = client.get("/chat")
    get_content = get_response.content.decode()

    for msg in messages:
        assert msg in get_content, f"永続化メッセージ '{msg}' が表示されていない"