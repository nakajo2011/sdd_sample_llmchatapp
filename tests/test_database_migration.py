"""システムプロンプトのデータ永続化テスト"""
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ServerSettings

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

@pytest.fixture
def clean_db():
    """テスト前後でデータベースをクリーンアップ"""
    try:
        engine = create_engine(TEST_DATABASE_URL)
        # テスト前のクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

        yield engine

        # テスト後のクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

    except Exception:
        pytest.skip("テスト用データベースに接続できません")

def test_system_prompt_null_handling(clean_db):
    """system_promptがNULLの場合のビジネスロジックをテスト"""
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        # system_promptをNULLで保存
        settings = ServerSettings(
            endpoint_url="http://test:11434",
            system_prompt=None
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

        # 読み込み時にNULLが正しく処理される
        saved_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert saved_settings is not None
        assert saved_settings.system_prompt is None

def test_system_prompt_empty_string_handling(clean_db):
    """system_promptが空文字列の場合のビジネスロジックをテスト"""
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        # system_promptを空文字列で保存
        settings = ServerSettings(
            endpoint_url="http://test:11434",
            system_prompt=""
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

        # 読み込み時に空文字列が正しく処理される
        saved_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert saved_settings is not None
        assert saved_settings.system_prompt == ""

def test_system_prompt_content_preservation(clean_db):
    """システムプロンプトの内容が正確に保存・復元されることをテスト"""
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    test_prompt = "You are a helpful assistant specialized in Python programming."

    with SessionLocal() as session:
        settings = ServerSettings(
            endpoint_url="http://test:11434",
            system_prompt=test_prompt
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

        # 内容が正確に保存・復元される
        saved_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert saved_settings is not None
        assert saved_settings.system_prompt == test_prompt