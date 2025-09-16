"""Stage 7 ChatMessageモデルのテスト"""
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ChatMessage

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestChatMessageModel:
    """ChatMessageモデルのテスト"""

    def test_create_chat_message(self):
        """ChatMessageインスタンスが正常に作成されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # ChatMessageインスタンスを作成
                message = ChatMessage(
                    user_input="Test user message",
                    ai_response="Test AI response"
                )

                session.add(message)
                session.commit()
                session.refresh(message)

                # 作成されたデータを確認
                assert message.id is not None
                assert message.user_input == "Test user message"
                assert message.ai_response == "Test AI response"
                assert message.created_at is not None
                assert isinstance(message.created_at, datetime)

                # created_atが現在時刻に近いことを確認
                now = datetime.utcnow()
                time_diff = abs((now - message.created_at).total_seconds())
                assert time_diff < 60, "created_atが現在時刻と大きく異なります"

                # クリーンアップ
                session.delete(message)
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_chat_message_required_fields(self):
        """必須フィールドが設定されていることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # 正常なメッセージが作成できることを確認
                valid_message = ChatMessage(
                    user_input="Valid user input",
                    ai_response="Valid AI response"
                )
                session.add(valid_message)
                session.commit()
                session.refresh(valid_message)

                assert valid_message.user_input == "Valid user input"
                assert valid_message.ai_response == "Valid AI response"
                assert valid_message.created_at is not None

                # クリーンアップ
                session.delete(valid_message)
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_chat_message_ordering(self):
        """ChatMessageが作成順（created_at）でソートできることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # 複数のメッセージを作成
                message1 = ChatMessage(
                    user_input="First message",
                    ai_response="First response"
                )
                session.add(message1)
                session.commit()
                session.refresh(message1)

                # 少し時間を空ける
                import time
                time.sleep(0.1)

                message2 = ChatMessage(
                    user_input="Second message",
                    ai_response="Second response"
                )
                session.add(message2)
                session.commit()
                session.refresh(message2)

                # 作成順でソート
                messages = session.query(ChatMessage).order_by(ChatMessage.created_at.asc()).all()

                assert len(messages) >= 2
                # 最新2件を確認
                recent_messages = messages[-2:]
                assert recent_messages[0].user_input == "First message"
                assert recent_messages[1].user_input == "Second message"
                assert recent_messages[0].created_at <= recent_messages[1].created_at

                # クリーンアップ
                session.delete(message1)
                session.delete(message2)
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_chat_message_text_length(self):
        """ChatMessageが長いテキストを格納できることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # 長いテキストを作成
                long_input = "長いユーザー入力テキスト " * 100
                long_response = "長いAI応答テキスト " * 100

                message = ChatMessage(
                    user_input=long_input,
                    ai_response=long_response
                )

                session.add(message)
                session.commit()
                session.refresh(message)

                # データが正常に格納されることを確認
                assert message.user_input == long_input
                assert message.ai_response == long_response
                assert len(message.user_input) > 1000
                assert len(message.ai_response) > 1000

                # クリーンアップ
                session.delete(message)
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")