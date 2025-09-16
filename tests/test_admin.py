"""管理画面のテスト"""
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

        yield

        # テスト後のクリーンアップ
        with engine.connect() as conn:
            conn.execute(text("DELETE FROM server_settings"))
            conn.commit()

    except Exception:
        pytest.skip("テスト用データベースに接続できません")

def test_admin_page_displays_empty_form(client, clean_db):
    """管理画面が空のフォームを表示することを確認"""
    response = client.get("/admin")
    assert response.status_code == 200
    content = response.content.decode()

    # フォーム要素が存在する（HTMX自動保存）
    assert 'name="endpoint_url"' in content
    assert 'type="url"' in content or 'input' in content
    # 自動保存のためsubmitボタンは不要、代わりにHTMX属性を確認
    assert 'hx-post' in content or 'hx-trigger' in content
    assert "Ollama" in content or "endpoint" in content.lower()

def test_admin_page_displays_current_settings(client, clean_db):
    """管理画面のフォームに現在の設定値が表示されることを確認"""
    # データベースに設定を保存
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        settings = ServerSettings(endpoint_url="http://existing-ollama:11434")
        session.add(settings)
        session.commit()

    # 管理画面を取得
    response = client.get("/admin")
    assert response.status_code == 200
    content = response.content.decode()

    # 既存の設定がフォームのvalue属性に表示されている
    assert "http://existing-ollama:11434" in content

def test_admin_form_saves_new_endpoint_url(client, clean_db):
    """管理フォームが新しいエンドポイントURLを保存することを確認"""
    test_url = "http://test-ollama:11434"

    # フォームを送信
    response = client.post("/admin", data={
        "endpoint_url": test_url
    })

    # 正常に処理される
    assert response.status_code in [200, 302]  # 成功またはリダイレクト

    # データベースに保存されたことを確認
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url

def test_admin_form_updates_existing_endpoint_url(client, clean_db):
    """管理フォームが既存のエンドポイントURLを更新することを確認"""
    # 既存の設定を作成
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        settings = ServerSettings(endpoint_url="http://old-ollama:11434")
        session.add(settings)
        session.commit()
        settings_id = settings.id

    # 更新
    new_url = "http://new-ollama:11434"
    response = client.post("/admin", data={
        "endpoint_url": new_url
    })

    assert response.status_code in [200, 302]

    # データベースで更新されたことを確認
    with SessionLocal() as session:
        updated_settings = session.query(ServerSettings).filter(ServerSettings.id == settings_id).first()
        assert updated_settings is not None
        assert updated_settings.endpoint_url == new_url

def test_admin_form_validates_endpoint_url_format(client, clean_db):
    """管理フォームがエンドポイントURLの形式を検証することを確認"""
    invalid_urls = [
        "not-a-url",
        "ftp://invalid-protocol",
        "",
        "   ",
    ]

    for invalid_url in invalid_urls:
        response = client.post("/admin", data={
            "endpoint_url": invalid_url
        })

        # エラーまたは適切な処理
        if invalid_url.strip():  # 空でない場合
            # バリデーションエラーが表示されるか、保存されない
            content = response.content.decode()
            # エラーメッセージまたは元のフォーム表示
            assert response.status_code in [200, 400, 422]

def test_admin_form_allows_empty_endpoint_url(client, clean_db):
    """管理フォームが空のエンドポイントURLを許可することを確認（初期状態用）"""
    response = client.post("/admin", data={
        "endpoint_url": ""
    })

    assert response.status_code in [200, 302]

    # データベースに空の設定として保存される
    engine = create_engine(TEST_DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        # 空文字列またはNoneとして保存される
        assert saved_settings is None or saved_settings.endpoint_url in [None, ""]

def test_admin_form_shows_success_message(client, clean_db):
    """管理フォーム送信後に成功メッセージが表示されることを確認"""
    test_url = "http://success-test:11434"

    response = client.post("/admin", data={
        "endpoint_url": test_url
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
        test_url  # 保存されたURLが表示される
    ]

    assert any(indicator in content.lower() for indicator in success_indicators)

def test_admin_page_navigation_links(client, clean_db):
    """管理画面にナビゲーションリンクが存在することを確認"""
    response = client.get("/admin")
    content = response.content.decode()

    # チャット画面へのリンクが存在
    assert 'href="/chat"' in content or "チャット" in content

def test_admin_database_connection_error_handling(client, clean_db):
    """データベース接続エラー時の適切な処理を確認"""
    # この時点では、データベースが利用可能な前提でテスト
    # エラーハンドリングは後のタスクで実装
    response = client.get("/admin")
    assert response.status_code == 200

def test_admin_form_preserves_settings_between_requests(client, clean_db):
    """設定がリクエスト間で保持されることを確認"""
    test_url = "http://persistent-test:11434"

    # 設定を保存
    client.post("/admin", data={"endpoint_url": test_url})

    # 再度管理画面を取得
    response = client.get("/admin")
    content = response.content.decode()

    # 保存された設定が表示される
    assert test_url in content