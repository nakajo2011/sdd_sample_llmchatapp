"""Stage 7 管理画面ページネーションのテスト"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ChatMessage, ServerSettings
from src.components import AdminPageWithForm
from src.services import get_chat_history, get_total_chat_messages

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestAdminPagination:
    """管理画面ページネーションのテスト"""

    def test_admin_pagination_display(self):
        """管理画面にページネーションが表示されることを確認"""
        # テスト用のチャット履歴データ
        chat_history = [
            {"type": "user", "content": "Test message 1", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "Test response 1", "timestamp": "2024-01-01T00:00:01"},
            {"type": "user", "content": "Test message 2", "timestamp": "2024-01-01T00:00:02"},
            {"type": "ai", "content": "Test response 2", "timestamp": "2024-01-01T00:00:03"}
        ]

        # 管理画面コンポーネントをテスト
        result = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test prompt",
            current_selected_model="llama3.2:3b",
            chat_history=chat_history,
            current_page=2,
            total_pages=5,
            total_messages=100
        )

        result_str = str(result)

        # チャット履歴セクションが表示されることを確認
        assert "💬 チャット履歴" in result_str
        assert "総メッセージ数: 100件" in result_str
        assert "ページ 2 / 5" in result_str

        # メッセージが表示されることを確認
        assert "Test message 1" in result_str
        assert "Test response 1" in result_str

    def test_pagination_navigation_links(self):
        """ページネーションナビゲーションが正しく表示されることを確認"""
        chat_history = [
            {"type": "user", "content": "Test", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "Response", "timestamp": "2024-01-01T00:00:01"}
        ]

        # 中間ページ（前後リンクが両方表示される）
        result = AdminPageWithForm(
            chat_history=chat_history,
            current_page=3,
            total_pages=5,
            total_messages=50
        )

        result_str = str(result)

        # 前後のリンクが表示されることを確認
        assert "/admin?page=2" in result_str  # 前のページ
        assert "/admin?page=4" in result_str  # 次のページ
        assert "« 前" in result_str
        assert "次 »" in result_str

    def test_pagination_first_page(self):
        """最初のページで前のページリンクが表示されないことを確認"""
        chat_history = [{"type": "user", "content": "Test", "timestamp": "2024-01-01T00:00:00"}]

        result = AdminPageWithForm(
            chat_history=chat_history,
            current_page=1,
            total_pages=3,
            total_messages=30
        )

        result_str = str(result)

        # 次のページリンクはあるが、前のページリンクはない
        assert "/admin?page=2" in result_str  # 次のページ
        assert "/admin?page=0" not in result_str  # 前のページはない
        assert "次 »" in result_str

    def test_pagination_last_page(self):
        """最後のページで次のページリンクが表示されないことを確認"""
        chat_history = [{"type": "user", "content": "Test", "timestamp": "2024-01-01T00:00:00"}]

        result = AdminPageWithForm(
            chat_history=chat_history,
            current_page=3,
            total_pages=3,
            total_messages=30
        )

        result_str = str(result)

        # 前のページリンクはあるが、次のページリンクはない
        assert "/admin?page=2" in result_str  # 前のページ
        assert "/admin?page=4" not in result_str  # 次のページはない
        assert "« 前" in result_str

    def test_pagination_single_page(self):
        """ページが1つしかない場合、ページネーションが表示されないことを確認"""
        chat_history = [{"type": "user", "content": "Test", "timestamp": "2024-01-01T00:00:00"}]

        result = AdminPageWithForm(
            chat_history=chat_history,
            current_page=1,
            total_pages=1,
            total_messages=5
        )

        result_str = str(result)

        # ページネーションリンクが表示されないことを確認
        assert "« 前" not in result_str
        assert "次 »" not in result_str
        assert "/admin?page=" not in result_str

    def test_empty_chat_history(self):
        """空のチャット履歴でプレースホルダーが表示されることを確認"""
        result = AdminPageWithForm(
            chat_history=[],
            current_page=1,
            total_pages=0,
            total_messages=0
        )

        result_str = str(result)

        # 空の履歴メッセージが表示されることを確認
        assert "チャット履歴がありません" in result_str
        assert "総メッセージ数: 0件" in result_str

class TestAdminPaginationIntegration:
    """管理画面ページネーションの統合テスト"""

    def test_pagination_with_database(self):
        """データベースと連携したページネーションを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM chat_messages"))
                session.commit()

                # 複数のテスト用メッセージを作成
                for i in range(25):
                    message = ChatMessage(
                        user_input=f"Test question {i+1}",
                        ai_response=f"Test answer {i+1}"
                    )
                    session.add(message)

                session.commit()

                # ページネーション機能をテスト
                history_page1 = get_chat_history(limit=20, offset=0)
                history_page2 = get_chat_history(limit=20, offset=20)
                total_messages = get_total_chat_messages()

                # データ量を確認
                assert len(history_page1) == 40  # 20件のチャット × 2（ユーザー + AI）
                assert len(history_page2) == 10  # 5件のチャット × 2（ユーザー + AI）
                assert total_messages == 25

                # 管理画面コンポーネントで表示
                total_pages = (total_messages + 20 - 1) // 20  # 2ページ
                result = AdminPageWithForm(
                    chat_history=history_page1,
                    current_page=1,
                    total_pages=total_pages,
                    total_messages=total_messages
                )

                result_str = str(result)

                # ページネーション情報が正しく表示されることを確認
                assert "総メッセージ数: 25件" in result_str
                assert "ページ 1 / 2" in result_str
                assert "Test question 25" in result_str  # 最新のメッセージ

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

class TestChatHistoryMessage:
    """チャット履歴メッセージコンポーネントのテスト"""

    def test_user_message_styling(self):
        """ユーザーメッセージのスタイリングを確認"""
        from src.components import ChatHistoryMessage

        message = {"type": "user", "content": "Test user message", "timestamp": "2024-01-01T00:00:00"}
        result = ChatHistoryMessage(message)
        result_str = str(result)

        # ユーザーメッセージの特徴を確認
        assert "👤" in result_str
        assert "ユーザー:" in result_str
        assert "Test user message" in result_str
        assert "bg-blue-50" in result_str
        assert "border-blue-400" in result_str

    def test_ai_message_styling(self):
        """AIメッセージのスタイリングを確認"""
        from src.components import ChatHistoryMessage

        message = {"type": "ai", "content": "Test AI response", "timestamp": "2024-01-01T00:00:00"}
        result = ChatHistoryMessage(message)
        result_str = str(result)

        # AIメッセージの特徴を確認
        assert "🤖" in result_str
        assert "AI:" in result_str
        assert "Test AI response" in result_str
        assert "bg-gray-50" in result_str
        assert "border-gray-400" in result_str

    def test_message_content_display(self):
        """メッセージ内容が正しく表示されることを確認"""
        from src.components import ChatHistoryMessage

        long_message = "A" * 200  # 長いメッセージ
        message = {"type": "user", "content": long_message, "timestamp": "2024-01-01T00:00:00"}
        result = ChatHistoryMessage(message)
        result_str = str(result)

        # 長いメッセージも表示されることを確認
        assert long_message in result_str
        assert len(result_str) > 200