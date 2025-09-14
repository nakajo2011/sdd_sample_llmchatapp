"""システムプロンプト管理画面のテスト"""
import pytest
from fasthtml.common import *
from src.app import app
from starlette.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import Base, ServerSettings

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

@pytest.fixture
def client():
    """テスト用のFastHTMLクライアントを作成"""
    return TestClient(app)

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

def test_admin_page_displays_system_prompt_field(client, clean_db):
    """管理画面にシステムプロンプトフィールドが表示されることを確認"""
    response = client.get("/admin")
    assert response.status_code == 200
    content = response.content.decode()

    # システムプロンプト関連のフィールドが存在する
    assert 'system_prompt' in content.lower() or 'システムプロンプト' in content
    assert 'textarea' in content.lower()

def test_admin_page_displays_current_system_prompt(client, clean_db):
    """管理画面が現在のシステムプロンプト設定を表示することを確認"""
    # データベースに設定を保存
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    test_system_prompt = "You are a helpful coding assistant."
    with SessionLocal() as session:
        settings = ServerSettings(
            endpoint_url="http://test-ollama:11434",
            system_prompt=test_system_prompt
        )
        session.add(settings)
        session.commit()

    # 管理画面を取得
    response = client.get("/admin")
    assert response.status_code == 200
    content = response.content.decode()

    # 既存の設定が表示されている
    assert test_system_prompt in content

def test_admin_form_saves_both_endpoint_and_system_prompt(client, clean_db):
    """管理フォームがエンドポイントURLとシステムプロンプトを一緒に保存することを確認"""
    test_url = "http://test-ollama:11434"
    test_prompt = "You are a helpful assistant specialized in Python programming."

    # フォームを送信
    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": test_prompt
    })

    # 正常に処理される
    assert response.status_code in [200, 302]  # 成功またはリダイレクト

    # データベースに両方が保存されたことを確認
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url
        assert saved_settings.system_prompt == test_prompt

def test_admin_form_updates_existing_system_prompt(client, clean_db):
    """管理フォームが既存のシステムプロンプトを更新することを確認"""
    # 既存の設定を作成
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        settings = ServerSettings(
            endpoint_url="http://old-ollama:11434",
            system_prompt="You are an old assistant."
        )
        session.add(settings)
        session.commit()
        settings_id = settings.id

    # 更新
    new_url = "http://new-ollama:11434"
    new_prompt = "You are a new and improved assistant."
    response = client.post("/admin", data={
        "endpoint_url": new_url,
        "system_prompt": new_prompt
    })

    assert response.status_code in [200, 302]

    # データベースで更新されたことを確認
    with SessionLocal() as session:
        updated_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert updated_settings is not None
        assert updated_settings.endpoint_url == new_url
        assert updated_settings.system_prompt == new_prompt

def test_admin_form_saves_empty_system_prompt(client, clean_db):
    """管理フォームが空のシステムプロンプトを保存することを確認"""
    test_url = "http://test-ollama:11434"

    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": ""
    })

    assert response.status_code in [200, 302]

    # データベースに空のシステムプロンプトとして保存される
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url
        assert saved_settings.system_prompt == ""

def test_admin_form_saves_long_system_prompt(client, clean_db):
    """管理フォームが長いシステムプロンプトを保存することを確認"""
    test_url = "http://test-ollama:11434"
    long_prompt = "You are a very detailed assistant. " * 50  # 約1500文字

    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": long_prompt
    })

    assert response.status_code in [200, 302]

    # データベースに長いテキストが保存される
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url
        assert saved_settings.system_prompt == long_prompt
        assert len(saved_settings.system_prompt) > 1000

def test_admin_form_shows_success_message_with_system_prompt(client, clean_db):
    """システムプロンプト保存後に成功メッセージが表示されることを確認"""
    test_url = "http://success-test:11434"
    test_prompt = "Success test prompt"

    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": test_prompt
    })

    content = response.content.decode()

    # 成功メッセージまたは設定が保存されたことを示すメッセージ
    success_indicators = [
        "保存",
        "更新",
        "成功",
        "saved",
        "updated",
        "success",
        test_url,  # 保存されたURLが表示される
        test_prompt  # 保存されたプロンプトが表示される
    ]

    assert any(indicator in content.lower() for indicator in success_indicators)

def test_admin_form_preserves_system_prompt_between_requests(client, clean_db):
    """システムプロンプト設定がリクエスト間で保持されることを確認"""
    test_url = "http://persistent-test:11434"
    test_prompt = "This should persist between requests."

    # 設定を保存
    client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": test_prompt
    })

    # 再度管理画面を取得
    response = client.get("/admin")
    content = response.content.decode()

    # 保存された設定が表示される
    assert test_url in content
    assert test_prompt in content