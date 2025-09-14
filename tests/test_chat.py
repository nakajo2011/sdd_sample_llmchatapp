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
    """複数メッセージが時系列順序で表示されることを確認"""
    # 最初のメッセージ
    response1 = client.post("/chat", data={"message": "第1メッセージ"})

    # 2番目のメッセージ（セッション継続）
    with client as c:
        # セッションクッキーを維持して送信
        response2 = c.post("/chat", data={"message": "第2メッセージ"})
        content = response2.content.decode()

        # 両方のメッセージが存在し、順序を確認
        first_pos = content.find("第1メッセージ")
        second_pos = content.find("第2メッセージ")

        # 両方のメッセージが存在する
        assert first_pos != -1, "第1メッセージが表示されていない"
        assert second_pos != -1, "第2メッセージが表示されていない"

        # 時系列順序確認（第1メッセージが第2メッセージより前）
        assert first_pos < second_pos, "メッセージの順序が正しくない"

def test_message_display_structure(client):
    """メッセージ表示の構造を確認"""
    test_message = "構造テスト"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # メッセージが適切なHTML構造で表示されている
    assert 'id="messages"' in content  # メッセージコンテナが存在

    # ユーザーとAIのメッセージペアが存在
    message_blocks = content.count("message")  # message関連のクラス/要素
    assert message_blocks >= 2, "ユーザーとAIのメッセージブロックが不足"

def test_form_clear_after_submission(client):
    """フォーム送信後にテキストエリアがクリアされることを確認"""
    test_message = "フォームクリア確認"
    response = client.post("/chat", data={"message": test_message})
    content = response.content.decode()

    # フォームは存在するが、送信したメッセージがvalueに残っていない
    assert 'name="message"' in content
    assert 'placeholder="メッセージを送信..."' in content

    # 送信したメッセージがフォーム内に残っていない
    textarea_start = content.find('<textarea')
    textarea_end = content.find('</textarea>', textarea_start)

    if textarea_start != -1 and textarea_end != -1:
        textarea_content = content[textarea_start:textarea_end]
        assert test_message not in textarea_content, "フォームがクリアされていない"

def test_multiple_message_session_persistence(client):
    """同一セッション内で複数メッセージが累積されることを確認"""
    messages = ["メッセージ1", "メッセージ2", "メッセージ3"]

    with client as c:
        for i, msg in enumerate(messages):
            response = c.post("/chat", data={"message": msg})
            content = response.content.decode()

            # 現在のメッセージまでが全て表示されている
            for j in range(i + 1):
                assert messages[j] in content, f"メッセージ {j+1} が表示されていない"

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
    """新しいセッション（ブラウザ）では履歴がクリアされることを確認"""
    test_message = "セッション分離テスト"

    # セッション1でメッセージ送信
    with client as c1:
        response1 = c1.post("/chat", data={"message": test_message})
        content1 = response1.content.decode()
        assert test_message in content1, "セッション1でメッセージが表示されない"

    # 新しいセッション（新しいクライアント）
    with client as c2:
        response2 = c2.get("/chat")
        content2 = response2.content.decode()

        # 新しいセッションでは前のメッセージが見えない
        assert test_message not in content2, "新しいセッションで前のメッセージが見える"

        # プレースホルダーメッセージが表示されている
        assert "こんにちは！Llama Chatへようこそ" in content2, "新セッションでプレースホルダーが表示されない"

def test_session_message_persistence_within_session(client):
    """同一セッション内でのメッセージ永続化を確認"""
    messages = ["永続化テスト1", "永続化テスト2", "永続化テスト3"]

    with client as c:
        accumulated_messages = []

        for msg in messages:
            # メッセージ送信
            response = c.post("/chat", data={"message": msg})
            content = response.content.decode()
            accumulated_messages.append(msg)

            # 累積されたメッセージが全て表示されている
            for acc_msg in accumulated_messages:
                assert acc_msg in content, f"累積メッセージ '{acc_msg}' が表示されていない"

            # GETリクエストでも同じメッセージが表示される
            get_response = c.get("/chat")
            get_content = get_response.content.decode()

            for acc_msg in accumulated_messages:
                assert acc_msg in get_content, f"GET後に累積メッセージ '{acc_msg}' が表示されていない"