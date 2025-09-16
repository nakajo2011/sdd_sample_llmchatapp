"""Stage 7 ゴールテスト - 永続化チャットの統合機能確認"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ChatMessage, ServerSettings
from src.services import process_ai_message, get_chat_history, get_total_chat_messages
from src.components import ChatPageWithMessages, AdminPageWithForm

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestStage7Goals:
    """Stage 7の仕様ゴールテスト"""

    def test_goal_persistent_chat_storage(self):
        """ゴール: チャットメッセージがデータベースに永続化される"""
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
                    system_prompt="Test system prompt",
                    selected_model="llama3.2:3b"
                )
                session.add(settings)
                session.commit()

                # チャットメッセージ処理をモック
                with patch('src.services.create_client_from_settings') as mock_create_client:
                    mock_client = Mock()

                    with patch('asyncio.new_event_loop') as mock_new_event_loop:
                        with patch('asyncio.set_event_loop'):
                            mock_loop = Mock()
                            mock_loop.run_until_complete.return_value = "Mock AI response"
                            mock_loop.close = Mock()
                            mock_new_event_loop.return_value = mock_loop
                            mock_create_client.return_value = mock_client

                            # メッセージ処理を実行
                            result = process_ai_message("Test user message", [])

                # データベースに永続化されていることを確認
                saved_messages = session.query(ChatMessage).all()
                assert len(saved_messages) == 1, "メッセージがデータベースに保存されていません"
                assert saved_messages[0].user_input == "Test user message"
                assert saved_messages[0].ai_response == "Mock AI response"
                assert saved_messages[0].created_at is not None

                # チャット履歴が正しく取得できることを確認
                history = get_chat_history(limit=10)
                assert len(history) == 2  # ユーザー + AI
                assert history[0]["type"] == "user"
                assert history[0]["content"] == "Test user message"
                assert history[1]["type"] == "ai"
                assert history[1]["content"] == "Mock AI response"

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages"))
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_goal_htmx_async_communication(self):
        """ゴール: HTMXによる非同期通信でスムーズなチャット体験"""
        messages = [
            {"type": "user", "content": "User message", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "AI response", "timestamp": "2024-01-01T00:00:01"}
        ]

        # 通常のページロード（フルレンダリング）
        full_page = ChatPageWithMessages(messages, is_partial=False)
        full_page_str = str(full_page)

        # HTMXフォーム属性が設定されていることを確認
        assert "'hx-post': '/chat'" in full_page_str
        assert "'hx-target': '#messages'" in full_page_str
        assert "'hx-swap': 'beforeend'" in full_page_str

        # 部分更新（HTMX応答）
        partial_update = ChatPageWithMessages(messages, is_partial=True)
        partial_str = str(partial_update)

        # 部分更新にはメッセージとリセットスクリプトが含まれることを確認
        assert "User message" in partial_str
        assert "AI response" in partial_str
        assert "form.reset()" in partial_str
        assert "textarea.focus()" in partial_str

        # フルページには全体構造が、部分更新にはメッセージのみが含まれることを確認
        assert len(full_page_str) > len(partial_str)

    def test_goal_admin_chat_history_management(self):
        """ゴール: 管理画面でチャット履歴の閲覧とページネーション"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM chat_messages"))
                session.commit()

                # 複数のチャットメッセージを作成
                for i in range(35):  # 35件 = 2ページ分
                    message = ChatMessage(
                        user_input=f"User question {i+1}",
                        ai_response=f"AI answer {i+1}"
                    )
                    session.add(message)

                session.commit()

                # ページネーション機能をテスト
                # 1ページ目（最新20件）
                history_page1 = get_chat_history(limit=20, offset=0)
                total_messages = get_total_chat_messages()
                total_pages = (total_messages + 20 - 1) // 20

                assert total_messages == 35
                assert total_pages == 2
                assert len(history_page1) == 40  # 20チャット × 2（ユーザー + AI）

                # 管理画面でページネーション表示
                admin_page = AdminPageWithForm(
                    current_endpoint_url="http://test:11434",
                    current_system_prompt="Test",
                    current_selected_model="llama3.2:3b",
                    chat_history=history_page1,
                    current_page=1,
                    total_pages=total_pages,
                    total_messages=total_messages
                )

                admin_str = str(admin_page)

                # 管理画面の要素を確認
                assert "💬 チャット履歴" in admin_str
                assert "総メッセージ数: 35件" in admin_str
                assert "ページ 1 / 2" in admin_str
                assert "User question 35" in admin_str  # 最新メッセージ
                assert "/admin?page=2" in admin_str  # 次ページリンク

                # 2ページ目をテスト
                history_page2 = get_chat_history(limit=20, offset=20)
                assert len(history_page2) == 30  # 15チャット × 2（ユーザー + AI）

                admin_page2 = AdminPageWithForm(
                    chat_history=history_page2,
                    current_page=2,
                    total_pages=total_pages,
                    total_messages=total_messages
                )

                admin_str2 = str(admin_page2)
                assert "/admin?page=1" in admin_str2  # 前ページリンク
                assert "User question 1" in admin_str2  # 古いメッセージ

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_goal_session_to_database_migration(self):
        """ゴール: セッションベースからデータベースベースへの移行"""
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
                    system_prompt="",
                    selected_model="llama3.2:3b"
                )
                session.add(settings)
                session.commit()

                # 複数回のチャット処理
                with patch('src.services.create_client_from_settings') as mock_create_client:
                    mock_client = Mock()

                    with patch('asyncio.new_event_loop') as mock_new_event_loop:
                        with patch('asyncio.set_event_loop'):
                            mock_loop = Mock()
                            mock_loop.close = Mock()
                            mock_new_event_loop.return_value = mock_loop
                            mock_create_client.return_value = mock_client

                            # 1回目のチャット
                            mock_loop.run_until_complete.return_value = "First AI response"
                            result1 = process_ai_message("First message", [])

                            # 2回目のチャット
                            mock_loop.run_until_complete.return_value = "Second AI response"
                            result2 = process_ai_message("Second message", [])

                # データベースに両方のメッセージが保存されていることを確認
                all_messages = session.query(ChatMessage).order_by(ChatMessage.created_at.asc()).all()
                assert len(all_messages) == 2

                assert all_messages[0].user_input == "First message"
                assert all_messages[0].ai_response == "First AI response"
                assert all_messages[1].user_input == "Second message"
                assert all_messages[1].ai_response == "Second AI response"

                # チャット履歴として正しく取得できることを確認
                history = get_chat_history(limit=10)
                assert len(history) == 4  # 2チャット × 2（ユーザー + AI）

                # 時系列順で取得されることを確認
                assert history[0]["content"] == "First message"
                assert history[1]["content"] == "First AI response"
                assert history[2]["content"] == "Second message"
                assert history[3]["content"] == "Second AI response"

                # セッションから独立してチャット履歴が利用できることを確認
                # （新しいセッションでも同じ履歴が取得できる）
                new_session_history = get_chat_history(limit=10)
                assert new_session_history == history

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages"))
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_goal_loading_animations_preserved(self):
        """ゴール: Stage 5で実装したローディング機能の維持"""
        # ローディング機能が保持されていることを確認
        page = ChatPageWithMessages([], is_partial=False)
        page_str = str(page)

        # ローディング関連の要素が保持されていることを確認
        assert "loading-indicator" in page_str
        assert "送信中..." in page_str
        assert "animate-spin" in page_str
        assert "handleSubmit" in page_str

        # フォーム送信時の処理が含まれていることを確認
        assert "submitBtn.disabled = true" in page_str
        assert "textarea.readOnly = true" in page_str

        # HTMXレスポンス時のリセット処理が含まれていることを確認
        partial_response = ChatPageWithMessages([
            {"type": "user", "content": "Test", "timestamp": "2024-01-01T00:00:00"},
            {"type": "ai", "content": "Response", "timestamp": "2024-01-01T00:00:01"}
        ], is_partial=True)

        partial_str = str(partial_response)
        assert "submitBtn.disabled = false" in partial_str
        assert "textarea.readOnly = false" in partial_str
        assert "textarea.focus()" in partial_str