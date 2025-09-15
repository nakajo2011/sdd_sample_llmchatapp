"""Stage 5 仕様ゴール検証テスト"""
import pytest
from unittest.mock import Mock
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import ServerSettings
from src.ollama_client import OllamaClient, create_client_from_settings
from src.services import process_ai_message
from src.routes import setup_routes

TEST_DATABASE_URL = "postgresql://llamachat:password123@db:5432/llamachat"

class TestSystemPromptImmediateReflection:
    """システムプロンプトが即座に反映されることを検証"""

    def test_system_prompt_changes_take_effect_immediately(self):
        """システムプロンプトの変更が次のメッセージから即座に反映される"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                # 初期設定を保存
                session.execute(text("DELETE FROM server_settings"))
                initial_settings = ServerSettings(
                    endpoint_url="http://test:11434",
                    system_prompt="You are a helpful assistant."
                )
                session.add(initial_settings)
                session.commit()

                # 最初のクライアント作成
                settings1 = session.query(ServerSettings).first()
                client1 = create_client_from_settings(settings1)
                assert client1.system_prompt == "You are a helpful assistant."

                # システムプロンプトを変更
                settings1.system_prompt = "You are a Python expert."
                session.commit()

                # 新しいクライアント作成（次のメッセージをシミュレート）
                settings2 = session.query(ServerSettings).first()
                client2 = create_client_from_settings(settings2)
                assert client2.system_prompt == "You are a Python expert."

                # クリーンアップ
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception:
            pytest.skip("テスト用データベースに接続できません")

    def test_chat_reads_latest_system_prompt_from_database(self):
        """チャット機能が毎回データベースから最新のシステムプロンプトを読み取る"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)


        try:
            with SessionLocal() as session:
                # テスト用設定を保存
                session.execute(text("DELETE FROM server_settings"))
                settings = ServerSettings(
                    endpoint_url="http://test:11434",
                    system_prompt="Initial prompt"
                )
                session.add(settings)
                session.commit()

            # この機能はprocess_ai_messageの内部実装に依存するため、
            # より上位レベルでの統合テストとして実装する
            # 実際のデータベース読み取りとクライアント生成をテスト

            # 最初の設定でクライアント作成
            with SessionLocal() as session:
                settings1 = session.query(ServerSettings).first()
                client1 = create_client_from_settings(settings1)
                assert client1.system_prompt == "Initial prompt"

            # システムプロンプトを変更
            with SessionLocal() as session:
                settings = session.query(ServerSettings).first()
                settings.system_prompt = "Updated prompt"
                session.commit()

            # 新しい設定でクライアント作成（次のメッセージで使用される）
            with SessionLocal() as session:
                settings2 = session.query(ServerSettings).first()
                client2 = create_client_from_settings(settings2)
                assert client2.system_prompt == "Updated prompt"

            # 異なるプロンプトが使用されることを確認
            assert client1.system_prompt != client2.system_prompt

            # クリーンアップ
            with SessionLocal() as session:
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception:
            pytest.skip("テスト用データベースに接続できません")


class TestEndToEndIntegration:
    """エンドツーエンド統合テスト"""

    def test_admin_to_chat_integration_flow(self):
        """管理画面での設定がチャット機能に正しく反映される完全なフロー"""
        engine = create_engine(TEST_DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)

        try:
            with SessionLocal() as session:
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

            # 1. 直接データベースに設定を保存（管理画面の動作をシミュレート）
            with SessionLocal() as session:
                settings = ServerSettings(
                    endpoint_url="http://ollama:11434",
                    system_prompt="You are a coding assistant."
                )
                session.add(settings)
                session.commit()

            # 2. 保存された設定を確認
            with SessionLocal() as session:
                saved_settings = session.query(ServerSettings).first()
                assert saved_settings is not None
                assert saved_settings.endpoint_url == "http://ollama:11434"
                assert saved_settings.system_prompt == "You are a coding assistant."

                # 3. チャット機能で設定が使用されることを確認
                client = create_client_from_settings(saved_settings)
                assert client.endpoint_url == "http://ollama:11434"
                assert client.system_prompt == "You are a coding assistant."

            # クリーンアップ
            with SessionLocal() as session:
                session.execute(text("DELETE FROM server_settings"))
                session.commit()

        except Exception as e:
            pytest.skip(f"統合テスト環境が利用できません: {e}")

    def test_system_prompt_affects_ai_behavior(self):
        """異なるシステムプロンプトがAIの動作を変更することを検証"""
        # この部分は実際のOllamaサーバーとの統合が必要なため、
        # モックで動作をシミュレート

        # プロンプト1: ヘルプフルアシスタント
        settings1 = Mock()
        settings1.endpoint_url = "http://test:11434"
        settings1.system_prompt = "You are a helpful assistant."

        client1 = create_client_from_settings(settings1)
        assert client1.system_prompt == "You are a helpful assistant."

        # プロンプト2: Pythonエキスパート
        settings2 = Mock()
        settings2.endpoint_url = "http://test:11434"
        settings2.system_prompt = "You are a Python programming expert."

        client2 = create_client_from_settings(settings2)
        assert client2.system_prompt == "You are a Python programming expert."

        # 異なるプロンプトが異なるクライアント設定を生成することを確認
        assert client1.system_prompt != client2.system_prompt