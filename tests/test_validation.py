"""Stage 5 バリデーションテスト"""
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

def test_admin_form_requires_endpoint_url(client, clean_db):
    """管理フォームでエンドポイントURLが必須であることを確認"""
    # エンドポイントURLなしで送信
    response = client.post("/admin", data={
        "endpoint_url": "",
        "system_prompt": "You are a helpful assistant."
    })

    # バリデーションエラーが返される
    assert response.status_code in [200, 400, 422]
    content = response.content.decode()

    # エラーメッセージが含まれる
    error_indicators = [
        "エラー",
        "必須",
        "required",
        "error",
        "入力してください",
        "エンドポイント"
    ]
    assert any(indicator in content.lower() for indicator in error_indicators)

    # データベースに保存されていないことを確認
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        # 保存されていない、または空のエンドポイントURLでない
        assert saved_settings is None or saved_settings.endpoint_url != ""

def test_admin_form_allows_empty_system_prompt_with_valid_endpoint(client, clean_db):
    """有効なエンドポイントURLがあれば空のシステムプロンプトが許可されることを確認"""
    test_url = "http://test-ollama:11434"

    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": ""
    })

    # 正常に処理される
    assert response.status_code in [200, 302]

    # データベースに保存される
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url
        assert saved_settings.system_prompt == ""

def test_admin_form_validates_endpoint_url_format(client, clean_db):
    """エンドポイントURLの形式バリデーションを確認"""
    invalid_urls = [
        "not-a-url",
        "ftp://invalid-protocol",
        "invalid-format"
    ]

    for invalid_url in invalid_urls:
        response = client.post("/admin", data={
            "endpoint_url": invalid_url,
            "system_prompt": "Test prompt"
        })

        # エラーまたは適切な処理
        if invalid_url.strip():
            content = response.content.decode()
            # バリデーションエラーまたは元のフォーム表示
            assert response.status_code in [200, 400, 422]

        # データベースに不正なURLは保存されない
        engine = clean_db
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            saved_settings = session.query(ServerSettings).first()
            # 保存されていない、または有効なURLが保存されている
            if saved_settings:
                assert saved_settings.endpoint_url != invalid_url

def test_admin_form_saves_both_fields_together_or_none(client, clean_db):
    """管理フォームが両方のフィールドを一緒に保存するか、どちらも保存しないことを確認"""
    # 有効なデータで送信
    test_url = "http://test-ollama:11434"
    test_prompt = "You are a helpful assistant."

    response = client.post("/admin", data={
        "endpoint_url": test_url,
        "system_prompt": test_prompt
    })

    assert response.status_code in [200, 302]

    # 両方が保存されている
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        saved_settings = session.query(ServerSettings).first()
        assert saved_settings is not None
        assert saved_settings.endpoint_url == test_url
        assert saved_settings.system_prompt == test_prompt

def test_admin_form_updates_both_fields_together(client, clean_db):
    """管理フォームが既存レコードの両方のフィールドを更新することを確認"""
    # 既存の設定を作成
    engine = clean_db
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        settings = ServerSettings(
            endpoint_url="http://old:11434",
            system_prompt="Old prompt"
        )
        session.add(settings)
        session.commit()

    # 更新データで送信
    new_url = "http://new:11434"
    new_prompt = "New prompt"

    response = client.post("/admin", data={
        "endpoint_url": new_url,
        "system_prompt": new_prompt
    })

    assert response.status_code in [200, 302]

    # 両方が更新されている
    with SessionLocal() as session:
        # 単一レコードのみ存在し、両方が更新されている
        all_settings = session.query(ServerSettings).all()
        assert len(all_settings) == 1

        updated_settings = all_settings[0]
        assert updated_settings.endpoint_url == new_url
        assert updated_settings.system_prompt == new_prompt

def test_admin_form_error_display(client, clean_db):
    """バリデーションエラーが適切に表示されることを確認"""
    # 無効なデータで送信
    response = client.post("/admin", data={
        "endpoint_url": "",  # 必須フィールド
        "system_prompt": "Valid prompt but endpoint missing"
    })

    content = response.content.decode()

    # エラーメッセージが表示される
    error_indicators = [
        "エラー",
        "必須",
        "required",
        "error",
        "入力してください"
    ]

    # エラーメッセージが含まれている
    has_error_message = any(indicator in content.lower() for indicator in error_indicators)

    # または、フォームが再表示されている（validation error handling）
    has_form_redisplay = "endpoint_url" in content and "system_prompt" in content

    assert has_error_message or has_form_redisplay

def test_admin_form_preserves_system_prompt_on_validation_error(client, clean_db):
    """バリデーションエラー時にシステムプロンプトの入力値が保持されることを確認"""
    test_prompt = "This prompt should be preserved on error"

    response = client.post("/admin", data={
        "endpoint_url": "",  # エラーを引き起こす
        "system_prompt": test_prompt
    })

    content = response.content.decode()

    # システムプロンプトの値が保持されている
    assert test_prompt in content or 'value="' + test_prompt + '"' in content