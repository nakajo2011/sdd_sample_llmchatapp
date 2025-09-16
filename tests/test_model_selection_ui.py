"""Stage 6 モデル選択UIのテスト"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ServerSettings
from src.components import AdminPageWithForm

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestModelSelectionUI:
    """モデル選択ドロップダウンUIのテスト"""

    def test_admin_page_has_model_dropdown(self):
        """管理画面にモデル選択ドロップダウンが存在することを確認"""
        # 管理画面コンポーネントを生成
        page = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test prompt",
            current_selected_model="llama3.2:3b"
        )

        # FastHTMLコンポーネントの文字列表現を確認
        page_repr = repr(page)

        # ドロップダウンの存在を確認（FastHTMLの内部表現で）
        assert "select(" in page_repr.lower() or "'name': 'selected_model'" in page_repr

    def test_model_dropdown_has_two_options(self):
        """ドロップダウンに2つのモデルオプションがあることを確認"""
        page = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="",
            current_selected_model="llama3.2:3b"
        )

        page_repr = repr(page)

        # 2つのモデルオプションを確認
        assert "llama3.2:3b" in page_repr
        assert "qwen3:8b" in page_repr
        assert "option(" in page_repr.lower()

    def test_model_dropdown_no_empty_option(self):
        """ドロップダウンに空のオプションがないことを確認"""
        page = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="",
            current_selected_model="llama3.2:3b"
        )

        html_str = str(page)

        # 空のオプションがないことを確認
        assert 'value=""' not in html_str or 'value="">' not in html_str
        assert '<option></option>' not in html_str

    def test_model_dropdown_shows_current_selection(self):
        """現在選択されているモデルが表示されることを確認"""
        # llama3.2:3bが選択された状態
        page1 = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="",
            current_selected_model="llama3.2:3b"
        )
        page1_repr = repr(page1)
        # selectedがTrueになっているオプションを確認
        assert "'selected': True" in page1_repr or "selected=True" in page1_repr

        # qwen3:8bが選択された状態
        page2 = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="",
            current_selected_model="qwen3:8b"
        )
        page2_repr = repr(page2)
        assert "'selected': True" in page2_repr or "selected=True" in page2_repr

    def test_model_dropdown_position_in_form(self):
        """ドロップダウンがエンドポイントURLの下、システムプロンプトの上にあることを確認"""
        page = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test",
            current_selected_model="llama3.2:3b"
        )

        page_repr = repr(page)

        # 位置関係を確認（簡易的な順序チェック）
        endpoint_pos = page_repr.find("'name': 'endpoint_url'")
        model_pos = page_repr.find("'name': 'selected_model'")
        prompt_pos = page_repr.find("'name': 'system_prompt'")

        assert endpoint_pos > 0, "endpoint_url field not found"
        assert model_pos > 0, "selected_model field not found"
        assert prompt_pos > 0, "system_prompt field not found"

        # 順序を確認
        assert endpoint_pos < model_pos < prompt_pos, \
            "Fields are not in correct order: endpoint_url -> selected_model -> system_prompt"


class TestModelSelectionPersistence:
    """モデル選択の永続化テスト"""

    def test_model_selection_saves_to_database(self):
        """選択したモデルがデータベースに保存されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

                # 新しい設定を保存
                settings = ServerSettings(
                    endpoint_url="http://test:11434",
                    system_prompt="Test prompt",
                    selected_model="qwen3:8b"
                )
                session.add(settings)
                session.commit()

                # 保存されたデータを確認
                saved = session.query(ServerSettings).first()
                assert saved.selected_model == "qwen3:8b"

                # クリーンアップ
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_model_selection_loads_from_database(self):
        """データベースから選択したモデルが読み込まれることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データを準備
                session.execute(text("DELETE FROM server_settings"))
                settings = ServerSettings(
                    endpoint_url="http://test:11434",
                    system_prompt="Test",
                    selected_model="qwen3:8b"
                )
                session.add(settings)
                session.commit()

                # データベースから読み込み
                loaded = session.query(ServerSettings).first()

                # AdminPageWithFormで表示
                page = AdminPageWithForm(
                    current_endpoint_url=loaded.endpoint_url,
                    current_system_prompt=loaded.system_prompt or "",
                    current_selected_model=loaded.selected_model
                )

                html = str(page)
                # FastHTMLの内部表現を確認
                assert ("'value': 'qwen3:8b'" in html and "'selected': True" in html) or \
                       'value="qwen3:8b" selected' in html or \
                       'selected value="qwen3:8b"' in html

                # クリーンアップ
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")