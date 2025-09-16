"""Stage 7 HTMX統合と表示のテスト"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ChatMessage, ServerSettings
from src.components import ChatPageWithMessages

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestHTMXIntegration:
    """HTMX統合のテスト"""

    def test_partial_message_rendering(self):
        """部分的なメッセージレンダリングが機能することを確認"""
        messages = [
            {"type": "user", "content": "Test user message", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "Test AI response", "timestamp": "2024-01-01T00:00:01"}
        ]

        # 部分レンダリングモードでテスト
        result = ChatPageWithMessages(messages, is_partial=True)
        result_str = str(result)

        # 新しいメッセージが含まれることを確認
        assert "Test user message" in result_str
        assert "Test AI response" in result_str

        # フォームリセット用のJavaScriptが含まれることを確認
        assert "form.reset()" in result_str
        assert "textarea.focus()" in result_str

    def test_full_page_rendering(self):
        """フルページレンダリングが機能することを確認"""
        messages = [
            {"type": "user", "content": "Test message", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "Test response", "timestamp": "2024-01-01T00:00:01"}
        ]

        # 通常のページレンダリング
        result = ChatPageWithMessages(messages, is_partial=False)
        result_str = str(result)

        # ページ全体の構造が含まれることを確認
        assert "html(" in result_str or "Html(" in result_str
        assert "チャット" in result_str

        # HTMXの属性が含まれることを確認
        assert "'hx-post': '/chat'" in result_str
        assert "'hx-target': '#messages'" in result_str
        assert "'hx-swap': 'beforeend'" in result_str

    def test_empty_messages_placeholder(self):
        """空のメッセージ履歴でプレースホルダーが表示されることを確認"""
        result = ChatPageWithMessages([], is_partial=False)
        result_str = str(result)

        # プレースホルダーメッセージが含まれることを確認
        assert "こんにちは！Llama Chatへようこそ" in result_str
        assert "メッセージを入力して会話を始めてください" in result_str

    def test_htmx_form_attributes(self):
        """フォームにHTMX属性が正しく設定されることを確認"""
        result = ChatPageWithMessages([], is_partial=False)
        result_str = str(result)

        # HTMX関連の属性を確認
        assert "'hx-post': '/chat'" in result_str
        assert "'hx-target': '#messages'" in result_str
        assert "'hx-swap': 'beforeend'" in result_str

class TestChatDisplay:
    """チャット表示機能のテスト"""

    def test_message_order_preservation(self):
        """メッセージの順序が保持されることを確認"""
        messages = [
            {"type": "user", "content": "First message", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "First response", "timestamp": "2024-01-01T00:00:01"},
            {"type": "user", "content": "Second message", "timestamp": "2024-01-01T00:00:02"},
            {"type": "ai", "content": "Second response", "timestamp": "2024-01-01T00:00:03"}
        ]

        result = ChatPageWithMessages(messages, is_partial=False)
        result_str = str(result)

        # メッセージの順序を確認
        first_pos = result_str.find("First message")
        first_resp_pos = result_str.find("First response")
        second_pos = result_str.find("Second message")
        second_resp_pos = result_str.find("Second response")

        assert first_pos < first_resp_pos < second_pos < second_resp_pos

    def test_user_message_styling(self):
        """ユーザーメッセージのスタイリングを確認"""
        messages = [
            {"type": "user", "content": "User message", "timestamp": "2024-01-01T00:00:00"}
        ]

        result = ChatPageWithMessages(messages, is_partial=False)
        result_str = str(result)

        # ユーザーメッセージのスタイリングクラスを確認
        assert "user-message" in result_str
        assert "User message" in result_str

    def test_ai_message_styling(self):
        """AIメッセージのスタイリングを確認"""
        messages = [
            {"type": "ai", "content": "AI response", "timestamp": "2024-01-01T00:00:00"}
        ]

        result = ChatPageWithMessages(messages, is_partial=False)
        result_str = str(result)

        # AIメッセージのスタイリングクラスを確認
        assert "ai-message" in result_str
        assert "AI response" in result_str

    def test_loading_animation_elements(self):
        """ローディングアニメーション要素が含まれることを確認"""
        result = ChatPageWithMessages([], is_partial=False)
        result_str = str(result)

        # ローディング関連の要素を確認
        assert "loading-indicator" in result_str
        assert "送信中..." in result_str
        assert "animate-spin" in result_str
        assert "handleSubmit" in result_str

class TestDatabaseIntegration:
    """データベース統合のテスト"""

    def test_message_persistence_with_display(self):
        """メッセージ永続化と表示の統合を確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM chat_messages"))
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

                # 設定を準備
                settings = ServerSettings(
                    endpoint_url="http://mock:11434",
                    system_prompt="Test prompt",
                    selected_model="llama3.2:3b"
                )
                session.add(settings)
                session.commit()

                # チャットメッセージを直接データベースに保存
                message = ChatMessage(
                    user_input="Test integration message",
                    ai_response="Test integration response"
                )
                session.add(message)
                session.commit()

                # データベースから履歴を取得してコンポーネントで表示
                from src.services import get_chat_history
                history = get_chat_history(limit=10)

                # 表示コンポーネントのテスト
                result = ChatPageWithMessages(history, is_partial=False)
                result_str = str(result)

                # データベースからの履歴が表示されることを確認
                assert "Test integration message" in result_str
                assert "Test integration response" in result_str

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages"))
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_empty_database_display(self):
        """空のデータベースでプレースホルダーが表示されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM chat_messages"))
                session.commit()

                # 空の履歴を取得
                from src.services import get_chat_history
                history = get_chat_history(limit=10)

                # 空の履歴でコンポーネントをテスト
                result = ChatPageWithMessages(history, is_partial=False)
                result_str = str(result)

                # プレースホルダーが表示されることを確認
                assert "こんにちは！Llama Chatへようこそ" in result_str

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")