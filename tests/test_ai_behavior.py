"""システムプロンプト統合のビジネスロジックテスト"""
import pytest
from unittest.mock import Mock
from src.ollama_client import create_client_from_settings

class TestSystemPromptBusinessLogic:
    """システムプロンプトのビジネスロジックをテスト"""

    def test_create_client_handles_null_system_prompt(self):
        """NULLシステムプロンプトが空文字列として扱われることを確認"""
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = None

        client = create_client_from_settings(mock_settings)
        assert client.system_prompt == ""

    def test_create_client_handles_empty_system_prompt(self):
        """空のシステムプロンプトが正しく処理されることを確認"""
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = ""

        client = create_client_from_settings(mock_settings)
        assert client.system_prompt == ""

    def test_create_client_preserves_system_prompt_content(self):
        """システムプロンプトの内容が正確に保持されることを確認"""
        test_prompt = "You are a helpful assistant."
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = test_prompt

        client = create_client_from_settings(mock_settings)
        assert client.system_prompt == test_prompt

    def test_create_client_requires_valid_endpoint(self):
        """有効なエンドポイントが必要であることを確認"""
        mock_settings = Mock()
        mock_settings.endpoint_url = None
        mock_settings.system_prompt = "Test prompt"

        with pytest.raises(ValueError):
            create_client_from_settings(mock_settings)

    def test_create_client_handles_missing_system_prompt_attribute(self):
        """system_prompt属性がない場合の処理を確認"""
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        # system_prompt属性を削除
        del mock_settings.system_prompt

        client = create_client_from_settings(mock_settings)
        assert client.system_prompt == ""