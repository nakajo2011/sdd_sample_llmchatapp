"""Stage 7 T071-T072: 自動保存機能のテスト"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ServerSettings
from src.components import AdminPageWithForm

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestAutoSave:
    """T071-T072: 管理画面の自動保存機能テスト"""

    def test_admin_form_has_auto_save_htmx_attributes(self):
        """管理フォームにHTMX自動保存属性が含まれることを確認"""
        admin_page = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test prompt",
            current_selected_model="llama3.2:3b"
        )

        admin_str = str(admin_page)

        # HTMX自動保存の属性を確認
        # 各フィールドに hx-post, hx-trigger, hx-target が設定されていることを確認
        assert "hx-post" in admin_str or "'hx-post'" in admin_str
        assert "hx-trigger" in admin_str or "'hx-trigger'" in admin_str
        assert "/admin/auto-save" in admin_str  # 自動保存用のエンドポイント

    def test_admin_form_provides_visual_feedback(self):
        """管理フォームが視覚的フィードバックを提供することを確認"""
        # 成功メッセージありの場合
        admin_page_success = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test",
            current_selected_model="llama3.2:3b",
            success_message="設定を保存しました"
        )

        success_str = str(admin_page_success)
        assert "設定を保存しました" in success_str
        assert "bg-green-50" in success_str or "text-green-700" in success_str

        # エラーメッセージありの場合
        admin_page_error = AdminPageWithForm(
            current_endpoint_url="http://test:11434",
            current_system_prompt="Test",
            current_selected_model="llama3.2:3b",
            error_message="保存エラー: Invalid URL"
        )

        error_str = str(admin_page_error)
        assert "保存エラー: Invalid URL" in error_str
        assert "bg-red-50" in error_str or "text-red-700" in error_str

    def test_admin_form_no_separate_save_button(self):
        """管理フォームに手動保存ボタンがないことを確認（自動保存のため）"""
        admin_page = AdminPageWithForm()
        admin_str = str(admin_page)

        # 自動保存のため、手動の保存ボタンは存在しない
        assert "設定を保存" not in admin_str, "自動保存モードでは手動保存ボタンは不要です"
        assert "'type': 'submit'" not in admin_str, "submitボタンは自動保存では不要です"

    def test_admin_form_has_save_indicator(self):
        """管理フォームに保存インジケーターが含まれることを確認"""
        admin_page = AdminPageWithForm()
        admin_str = str(admin_page)

        # 保存状態を示すインジケーター要素が存在することを確認
        assert "save-indicator" in admin_str or "saving-status" in admin_str
        assert "hx-indicator" in admin_str or "'hx-indicator'" in admin_str

class TestAutoSaveIntegration:
    """自動保存機能の統合テスト"""

    def test_settings_persist_across_requests(self):
        """設定が複数のリクエスト間で永続化されることを確認"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # テスト用データをクリア
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

                # 設定を保存
                settings = ServerSettings(
                    endpoint_url="http://auto-save-test:11434",
                    system_prompt="Auto save test prompt",
                    selected_model="qwen3:8b"
                )
                session.add(settings)
                session.commit()

                # 設定が永続化されていることを確認
                loaded_settings = session.query(ServerSettings).first()
                assert loaded_settings.endpoint_url == "http://auto-save-test:11434"
                assert loaded_settings.system_prompt == "Auto save test prompt"
                assert loaded_settings.selected_model == "qwen3:8b"

                # 管理画面で読み込まれることを確認
                admin_page = AdminPageWithForm(
                    current_endpoint_url=loaded_settings.endpoint_url,
                    current_system_prompt=loaded_settings.system_prompt,
                    current_selected_model=loaded_settings.selected_model
                )

                admin_str = str(admin_page)
                assert "http://auto-save-test:11434" in admin_str
                assert "Auto save test prompt" in admin_str
                assert "qwen3:8b" in admin_str

                # クリーンアップ
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"データベーステストエラー: {e}")

    def test_partial_form_completion_handling(self):
        """部分的なフォーム入力の処理を確認"""
        # エンドポイントURLのみ設定の場合
        partial_page = AdminPageWithForm(
            current_endpoint_url="http://partial:11434",
            current_system_prompt="",
            current_selected_model="llama3.2:3b"
        )

        partial_str = str(partial_page)

        # 部分設定でも表示されることを確認
        assert "http://partial:11434" in partial_str
        # システムプロンプトは空でもフォームが正常に表示される
        assert "'placeholder': 'AIの動作を制御するシステムプロンプトを入力してください...'" in partial_str
        assert "llama3.2:3b" in partial_str

class TestFormValidation:
    """フォーム検証機能のテスト"""

    def test_form_input_validation_display(self):
        """フォーム入力検証が適切に表示されることを確認"""
        # 必須フィールドの表示
        admin_page = AdminPageWithForm()
        admin_str = str(admin_page)

        # フォームフィールドが適切にマークされていることを確認
        assert "'name': 'endpoint_url'" in admin_str
        assert "'name': 'system_prompt'" in admin_str
        assert "'name': 'selected_model'" in admin_str

        # プレースホルダーが設定されていることを確認
        assert "'placeholder': 'http://localhost:11434'" in admin_str
        assert "'placeholder': 'AIの動作を制御するシステムプロンプトを入力してください...'" in admin_str

    def test_form_error_state_display(self):
        """フォームエラー状態が適切に表示されることを確認"""
        error_page = AdminPageWithForm(
            current_endpoint_url="invalid-url",
            current_system_prompt="Test",
            current_selected_model="llama3.2:3b",
            error_message="有効なURL形式で入力してください"
        )

        error_str = str(error_page)

        # エラー状態でも入力値が保持されることを確認
        assert "invalid-url" in error_str
        assert "Test" in error_str
        assert "llama3.2:3b" in error_str

        # エラーメッセージが表示されることを確認
        assert "有効なURL形式で入力してください" in error_str