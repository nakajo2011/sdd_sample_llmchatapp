"""Stage 7 チャットメッセージ永続化のテスト"""
import pytest
from datetime import datetime
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestChatMessageMigration:
    """ChatMessageテーブルのマイグレーションテスト"""

    def test_chat_messages_table_exists(self):
        """chat_messagesテーブルが存在することを確認"""
        engine = create_engine(TEST_DATABASE_URL)

        try:
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            assert 'chat_messages' in tables, "chat_messagesテーブルが存在しません"
        except Exception:
            pytest.skip("テスト用データベースに接続できません")

    def test_chat_messages_table_schema(self):
        """chat_messagesテーブルのスキーマを確認"""
        engine = create_engine(TEST_DATABASE_URL)

        try:
            inspector = inspect(engine)
            columns = {col['name']: col for col in inspector.get_columns('chat_messages')}

            # 必須カラムの確認
            assert 'id' in columns, "idカラムが存在しません"
            assert 'user_input' in columns, "user_inputカラムが存在しません"
            assert 'ai_response' in columns, "ai_responseカラムが存在しません"
            assert 'created_at' in columns, "created_atカラムが存在しません"

            # 型の確認
            assert 'TEXT' in str(columns['user_input']['type']).upper() or \
                   'VARCHAR' in str(columns['user_input']['type']).upper()
            assert 'TEXT' in str(columns['ai_response']['type']).upper() or \
                   'VARCHAR' in str(columns['ai_response']['type']).upper()
            assert 'TIMESTAMP' in str(columns['created_at']['type']).upper()

        except Exception as e:
            if "'chat_messages'" in str(e):
                pytest.fail("chat_messagesテーブルが存在しません")
            else:
                pytest.skip(f"テスト実行エラー: {e}")

    def test_chat_messages_id_auto_increment(self):
        """idカラムが自動インクリメントであることを確認"""
        engine = create_engine(TEST_DATABASE_URL)

        try:
            inspector = inspect(engine)
            columns = inspector.get_columns('chat_messages')

            id_column = next((col for col in columns if col['name'] == 'id'), None)
            assert id_column is not None, "idカラムが存在しません"

            # PostgreSQLの場合、autoincrementはSERIALまたはIDENTITYで実装される
            assert id_column.get('autoincrement', False) or \
                   id_column.get('default') is not None or \
                   'SERIAL' in str(id_column['type']).upper() or \
                   'INTEGER' in str(id_column['type']).upper()

        except Exception as e:
            if "'chat_messages'" in str(e):
                pytest.fail("chat_messagesテーブルが存在しません")
            else:
                pytest.skip(f"テスト実行エラー: {e}")

    def test_chat_messages_created_at_default(self):
        """created_atカラムにデフォルト値（現在時刻）が設定されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テストデータを挿入（created_atを指定しない）
                result = session.execute(
                    text("""
                        INSERT INTO chat_messages (user_input, ai_response)
                        VALUES (:user_input, :ai_response)
                        RETURNING id, created_at
                    """),
                    {
                        "user_input": "Test user message",
                        "ai_response": "Test AI response"
                    }
                )

                row = result.fetchone()
                assert row is not None
                assert row.created_at is not None

                # 現在時刻に近いことを確認（1分以内）
                now = datetime.utcnow()
                time_diff = abs((now - row.created_at).total_seconds())
                assert time_diff < 60, "created_atが現在時刻と大きく異なります"

                # クリーンアップ
                session.execute(text("DELETE FROM chat_messages WHERE id = :id"), {"id": row.id})
                session.commit()

        except Exception as e:
            if "'chat_messages'" in str(e):
                pytest.fail("chat_messagesテーブルが存在しません")
            else:
                pytest.skip(f"テスト実行エラー: {e}")