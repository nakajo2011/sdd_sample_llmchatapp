"""AI動作とシステムプロンプト統合のテスト"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from src.ollama_client import OllamaClient, create_client_from_settings
from src.models import ServerSettings

class TestSystemPromptAIBehavior:
    """システムプロンプトがAI動作に与える影響をテスト"""

    @pytest.mark.asyncio
    async def test_ollama_client_uses_system_prompt_from_database(self):
        """OllamaClientがデータベースからのシステムプロンプトを使用することを確認"""
        # モック設定
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = "You are a helpful coding assistant."

        # クライアント作成
        client = create_client_from_settings(mock_settings)

        # システムプロンプトが正しく設定される
        assert client.system_prompt == "You are a helpful coding assistant."

        # httpxレスポンスをモック
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "I can help you with coding!"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Help me with Python")

            # システムプロンプトが含まれたAPIコールが行われる
            request_data = mock_post.call_args[1]["json"]
            assert request_data["messages"][0]["role"] == "system"
            assert request_data["messages"][0]["content"] == "You are a helpful coding assistant."
            assert request_data["messages"][1]["role"] == "user"
            assert request_data["messages"][1]["content"] == "Help me with Python"

    @pytest.mark.asyncio
    async def test_ollama_client_handles_empty_system_prompt(self):
        """空のシステムプロンプトが正しく処理されることを確認"""
        # モック設定（空のシステムプロンプト）
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = ""

        client = create_client_from_settings(mock_settings)
        assert client.system_prompt == ""

        # httpxレスポンスをモック
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Default response"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Hello")

            # 空のシステムプロンプトでAPIコールが行われる
            request_data = mock_post.call_args[1]["json"]
            assert request_data["messages"][0]["role"] == "system"
            assert request_data["messages"][0]["content"] == ""

    @pytest.mark.asyncio
    async def test_ollama_client_handles_null_system_prompt(self):
        """NULLのシステムプロンプトが正しく処理されることを確認"""
        # モック設定（NULLのシステムプロンプト）
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = None

        client = create_client_from_settings(mock_settings)
        # NULLは空文字列として扱われる
        assert client.system_prompt == ""

        # httpxレスポンスをモック
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Default response"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Hello")

            # 空文字列のシステムプロンプトでAPIコールが行われる
            request_data = mock_post.call_args[1]["json"]
            assert request_data["messages"][0]["role"] == "system"
            assert request_data["messages"][0]["content"] == ""

    @pytest.mark.asyncio
    async def test_different_system_prompts_affect_api_calls(self):
        """異なるシステムプロンプトがAPIコールに反映されることを確認"""
        test_prompts = [
            "You are a Python expert.",
            "You are a JavaScript specialist.",
            "You are a helpful assistant that always responds in Japanese."
        ]

        for prompt in test_prompts:
            mock_settings = Mock()
            mock_settings.endpoint_url = "http://test:11434"
            mock_settings.system_prompt = prompt

            client = create_client_from_settings(mock_settings)

            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "message": {
                    "role": "assistant",
                    "content": f"Response with {prompt}"
                }
            }

            with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
                response = await client.chat("Test message")

                # 各システムプロンプトが正しくAPIコールに含まれる
                request_data = mock_post.call_args[1]["json"]
                assert request_data["messages"][0]["content"] == prompt

    def test_create_client_from_settings_with_system_prompt(self):
        """create_client_from_settings関数がシステムプロンプトを正しく処理することを確認"""
        # テスト用設定
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = "Custom system prompt"

        client = create_client_from_settings(mock_settings)

        # クライアントが正しく設定される
        assert isinstance(client, OllamaClient)
        assert client.endpoint_url == "http://test:11434"
        assert client.system_prompt == "Custom system prompt"
        assert client.model == "llama3.2:3b"

    def test_create_client_from_settings_preserves_long_system_prompt(self):
        """長いシステムプロンプトが正しく保持されることを確認"""
        long_prompt = "You are a very detailed assistant. " * 100  # 長いプロンプト

        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = long_prompt

        client = create_client_from_settings(mock_settings)

        # 長いシステムプロンプトが完全に保持される
        assert client.system_prompt == long_prompt
        assert len(client.system_prompt) > 2000  # 長いテキストであることを確認

    @pytest.mark.asyncio
    async def test_chat_functionality_with_multiline_system_prompt(self):
        """複数行のシステムプロンプトが正しく処理されることを確認"""
        multiline_prompt = """You are a helpful assistant.
You should:
1. Be polite
2. Be accurate
3. Be concise"""

        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.system_prompt = multiline_prompt

        client = create_client_from_settings(mock_settings)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Multiline prompt response"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Hello")

            # 複数行のシステムプロンプトが正しく送信される
            request_data = mock_post.call_args[1]["json"]
            assert request_data["messages"][0]["content"] == multiline_prompt
            assert "\n" in request_data["messages"][0]["content"]

    def test_system_prompt_integration_error_handling(self):
        """システムプロンプト統合時のエラーハンドリングを確認"""
        # 設定がNoneの場合
        with pytest.raises((ValueError, TypeError)):
            create_client_from_settings(None)

        # エンドポイントURLがない場合
        mock_settings = Mock()
        mock_settings.endpoint_url = None
        mock_settings.system_prompt = "Test prompt"

        with pytest.raises((ValueError, TypeError)):
            create_client_from_settings(mock_settings)