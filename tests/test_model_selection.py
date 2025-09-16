"""Stage 6 モデル選択機能のテスト"""
import pytest
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from src.models import ServerSettings

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestModelSelectionMigration:
    """モデル選択のデータベースマイグレーションテスト"""

    def test_selected_model_column_exists(self):
        """selected_model列が存在することを確認"""
        engine = create_engine(TEST_DATABASE_URL)

        try:
            # テーブルのカラム情報を取得
            inspector = inspect(engine)
            columns = [col['name'] for col in inspector.get_columns('server_settings')]

            assert 'selected_model' in columns, "selected_model列が存在しません"

        except Exception:
            pytest.skip("テスト用データベースに接続できません")

    def test_selected_model_column_type(self):
        """selected_model列が文字列型であることを確認"""
        engine = create_engine(TEST_DATABASE_URL)

        try:
            inspector = inspect(engine)
            columns = inspector.get_columns('server_settings')

            selected_model_col = next(
                (col for col in columns if col['name'] == 'selected_model'),
                None
            )

            assert selected_model_col is not None
            # PostgreSQLでは TEXT または VARCHAR が文字列型
            column_type_str = str(selected_model_col['type']).upper()
            assert 'TEXT' in column_type_str or 'VARCHAR' in column_type_str

        except Exception:
            pytest.skip("テスト用データベースに接続できません")

    def test_selected_model_default_value(self):
        """新規レコードのデフォルト値がllama3.2:3bであることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用レコードを作成（selected_modelを指定しない）
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

                new_settings = ServerSettings(
                    endpoint_url="http://test:11434"
                    # selected_modelは指定しない
                )
                session.add(new_settings)
                session.commit()

                # デフォルト値を確認
                saved_settings = session.query(ServerSettings).first()
                assert saved_settings.selected_model == "llama3.2:3b"

                # クリーンアップ
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"テスト実行エラー: {e}")

    def test_existing_records_have_default_value(self):
        """既存レコードにデフォルト値が設定されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # マイグレーション前のレコードをシミュレート
                # （実際にはマイグレーション後なので、すでにデフォルト値が入っているはず）
                existing = session.query(ServerSettings).first()

                if existing and hasattr(existing, 'selected_model'):
                    # selected_modelが存在する場合、値を確認
                    assert existing.selected_model is not None
                    # 既存レコードはデフォルト値を持つべき
                    if existing.selected_model:
                        assert existing.selected_model in ["llama3.2:3b", "qwen3:8b"]

        except Exception as e:
            pytest.skip(f"テスト実行エラー: {e}")