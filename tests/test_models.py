"""SQLAlchemyモデルのテスト"""
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError
from src.models import Base, ServerSettings

# テスト用データベースURL
TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"


@pytest.fixture
def db_session():
    """テスト用データベースセッションのフィクスチャ"""
    try:
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        # テーブルを作成
        Base.metadata.create_all(bind=engine)

        session = SessionLocal()
        yield session

        # テスト後のクリーンアップ
        session.rollback()
        session.close()

        # テストデータをクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

    except OperationalError:
        pytest.skip("テスト用データベースに接続できません")


def test_server_settings_model_creation(db_session):
    """ServerSettingsモデルの作成とCRUD操作をテスト"""
    # CREATE - 新しい設定を作成
    settings = ServerSettings(endpoint_url="http://localhost:11434")
    db_session.add(settings)
    db_session.commit()

    # idが自動的に設定されている
    assert settings.id is not None
    assert settings.endpoint_url == "http://localhost:11434"
    assert settings.created_at is not None
    assert settings.updated_at is not None


def test_server_settings_read_operations(db_session):
    """ServerSettingsモデルの読み取り操作をテスト"""
    # テストデータを作成
    settings = ServerSettings(endpoint_url="http://test-ollama:11434")
    db_session.add(settings)
    db_session.commit()

    # READ - IDで検索
    found_settings = db_session.query(ServerSettings).filter(ServerSettings.id == settings.id).first()
    assert found_settings is not None
    assert found_settings.endpoint_url == "http://test-ollama:11434"

    # READ - endpoint_urlで検索
    found_by_url = db_session.query(ServerSettings).filter(
        ServerSettings.endpoint_url == "http://test-ollama:11434"
    ).first()
    assert found_by_url is not None
    assert found_by_url.id == settings.id


def test_server_settings_update_operations(db_session):
    """ServerSettingsモデルの更新操作をテスト"""
    # テストデータを作成
    settings = ServerSettings(endpoint_url="http://original:11434")
    db_session.add(settings)
    db_session.commit()

    original_updated_at = settings.updated_at

    # UPDATE - エンドポイントURLを更新
    settings.endpoint_url = "http://updated:11434"
    db_session.commit()

    # 更新されたデータを確認
    updated_settings = db_session.query(ServerSettings).filter(ServerSettings.id == settings.id).first()
    assert updated_settings.endpoint_url == "http://updated:11434"
    assert updated_settings.updated_at > original_updated_at


def test_server_settings_delete_operations(db_session):
    """ServerSettingsモデルの削除操作をテスト"""
    # テストデータを作成
    settings = ServerSettings(endpoint_url="http://to-delete:11434")
    db_session.add(settings)
    db_session.commit()

    settings_id = settings.id

    # DELETE - 設定を削除
    db_session.delete(settings)
    db_session.commit()

    # 削除されたことを確認
    deleted_settings = db_session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
    assert deleted_settings is None


def test_server_settings_nullable_endpoint_url(db_session):
    """endpoint_urlがNULL許可であることをテスト"""
    # endpoint_urlがNoneでも作成できる
    settings = ServerSettings(endpoint_url=None)
    db_session.add(settings)
    db_session.commit()

    # データベースから取得して確認
    saved_settings = db_session.query(ServerSettings).filter(ServerSettings.id == settings.id).first()
    assert saved_settings is not None
    assert saved_settings.endpoint_url is None


def test_server_settings_validation():
    """ServerSettingsモデルのバリデーションをテスト"""
    # モデルインスタンスの作成
    settings = ServerSettings(endpoint_url="http://localhost:11434")

    # 基本的な属性が設定されている
    assert hasattr(settings, 'id')
    assert hasattr(settings, 'endpoint_url')
    assert hasattr(settings, 'created_at')
    assert hasattr(settings, 'updated_at')


def test_server_settings_table_name():
    """ServerSettingsモデルのテーブル名が正しいことをテスト"""
    assert ServerSettings.__tablename__ == "server_settings"


def test_server_settings_get_or_create_functionality(db_session):
    """設定の取得または作成の機能をテスト（将来のユーティリティ関数用）"""
    # 最初は設定が存在しない
    existing = db_session.query(ServerSettings).first()
    assert existing is None

    # 新しい設定を作成
    settings = ServerSettings(endpoint_url="http://new:11434")
    db_session.add(settings)
    db_session.commit()

    # 設定が存在することを確認
    found = db_session.query(ServerSettings).first()
    assert found is not None
    assert found.endpoint_url == "http://new:11434"