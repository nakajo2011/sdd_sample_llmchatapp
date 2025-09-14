"""データベースマイグレーションのテスト"""
import pytest
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from src.models import Base, ServerSettings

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

def test_server_settings_table_has_system_prompt_column(clean_db):
    """ServerSettingsテーブルにsystem_promptカラムが存在することを確認"""
    engine = clean_db
    inspector = inspect(engine)

    # server_settingsテーブルのカラム情報を取得
    columns = inspector.get_columns('server_settings')
    column_names = [col['name'] for col in columns]

    # system_promptカラムが存在する
    assert 'system_prompt' in column_names

    # system_promptカラムの型をチェック
    system_prompt_col = next(col for col in columns if col['name'] == 'system_prompt')
    assert system_prompt_col['type'].__class__.__name__ in ['TEXT', 'VARCHAR']

    # system_promptカラムはNULL可能
    assert system_prompt_col['nullable'] is True

def test_server_settings_model_has_system_prompt_field():
    """ServerSettingsモデルにsystem_promptフィールドが存在することを確認"""
    # モデルにsystem_prompt属性が存在する
    assert hasattr(ServerSettings, 'system_prompt')

    # system_promptフィールドの型をチェック（実装後に有効になる）
    # このテストは最初は失敗するはず（RED段階）

def test_system_prompt_database_operations(clean_db):
    """system_promptカラムでのデータベース操作をテスト"""
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        # system_promptを含む設定を保存
        settings = ServerSettings(
            endpoint_url="http://test:11434",
            system_prompt="You are a helpful assistant."
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

        # 保存されたデータを読み込み
        saved_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == "http://test:11434"
        assert saved_settings.system_prompt == "You are a helpful assistant."

def test_system_prompt_null_handling(clean_db):
    """system_promptがNULLの場合の処理をテスト"""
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
    """system_promptが空文字列の場合の処理をテスト"""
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

def test_system_prompt_long_text_handling(clean_db):
    """system_promptに長いテキストを保存できることを確認"""
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    # 長いシステムプロンプト（1000文字）
    long_prompt = "You are a helpful AI assistant. " * 40  # 約1000文字

    with SessionLocal() as session:
        settings = ServerSettings(
            endpoint_url="http://test:11434",
            system_prompt=long_prompt
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

        # 長いテキストが正しく保存・読み込みされる
        saved_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert saved_settings is not None
        assert saved_settings.system_prompt == long_prompt
        assert len(saved_settings.system_prompt) > 500  # 長いテキストであることを確認