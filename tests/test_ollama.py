"""Ollama統合のテスト"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
import httpx
from src.ollama_client import OllamaClient, OllamaConnectionError, OllamaAPIError

class TestOllamaClient:
    """OllamaClientクラスのテスト"""

    def test_ollama_client_initialization(self):
        """OllamaClientの初期化をテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        assert client.endpoint_url == endpoint
        assert client.model == "llama3.2:3b"
        assert client.system_prompt == ""

    def test_ollama_client_initialization_with_custom_model(self):
        """カスタムモデルでのOllamaClient初期化をテスト"""
        endpoint = "http://localhost:11434"
        model = "qwen3:8b"
        system_prompt = "You are a helpful assistant."

        client = OllamaClient(endpoint, model=model, system_prompt=system_prompt)

        assert client.endpoint_url == endpoint
        assert client.model == model
        assert client.system_prompt == system_prompt

    @pytest.mark.asyncio
    async def test_ollama_client_successful_chat(self):
        """正常なチャット処理をテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        # httpxレスポンスをモック
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Hello! How can I help you today?"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Hello")

            assert response == "Hello! How can I help you today?"

            # 正しいAPIエンドポイントが呼ばれた
            mock_post.assert_called_once()
            args, kwargs = mock_post.call_args
            assert args[0] == f"{endpoint}/api/chat"

            # 正しいリクエストボディ
            request_data = kwargs["json"]
            assert request_data["model"] == "llama3.2:3b"
            assert request_data["stream"] == False
            assert len(request_data["messages"]) == 2
            assert request_data["messages"][0]["role"] == "system"
            assert request_data["messages"][0]["content"] == ""
            assert request_data["messages"][1]["role"] == "user"
            assert request_data["messages"][1]["content"] == "Hello"

    @pytest.mark.asyncio
    async def test_ollama_client_with_system_prompt(self):
        """システムプロンプト付きのチャット処理をテスト"""
        endpoint = "http://localhost:11434"
        system_prompt = "You are a helpful coding assistant."
        client = OllamaClient(endpoint, system_prompt=system_prompt)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "I can help you with coding!"
            }
        }

        with patch('httpx.AsyncClient.post', return_value=mock_response) as mock_post:
            response = await client.chat("Help me code")

            # システムプロンプトが含まれている
            request_data = mock_post.call_args[1]["json"]
            assert request_data["messages"][0]["content"] == system_prompt

    @pytest.mark.asyncio
    async def test_ollama_client_connection_error(self):
        """Ollama接続エラーをテスト"""
        endpoint = "http://unreachable:11434"
        client = OllamaClient(endpoint)

        with patch('httpx.AsyncClient.post', side_effect=httpx.ConnectError("Connection failed")):
            with pytest.raises(OllamaConnectionError) as exc_info:
                await client.chat("Hello")

            assert "接続できません" in str(exc_info.value)
            assert endpoint in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_ollama_client_api_error(self):
        """OllamaAPIエラーをテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.text = "Model not found"

        with patch('httpx.AsyncClient.post', return_value=mock_response):
            with pytest.raises(OllamaAPIError) as exc_info:
                await client.chat("Hello")

            assert "APIエラー" in str(exc_info.value)
            assert "404" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_ollama_client_timeout_error(self):
        """Ollamaタイムアウトエラーをテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        with patch('httpx.AsyncClient.post', side_effect=httpx.TimeoutException("Request timeout")):
            with pytest.raises(OllamaConnectionError) as exc_info:
                await client.chat("Hello")

            assert "タイムアウト" in str(exc_info.value) or "接続できません" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_ollama_client_invalid_response_format(self):
        """無効なレスポンス形式の処理をテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"invalid": "format"}

        with patch('httpx.AsyncClient.post', return_value=mock_response):
            with pytest.raises(OllamaAPIError) as exc_info:
                await client.chat("Hello")

            assert "レスポンス形式が無効" in str(exc_info.value) or "APIエラー" in str(exc_info.value)

    def test_ollama_client_validate_endpoint_url(self):
        """エンドポイントURL検証をテスト"""
        # 有効なURL
        valid_urls = [
            "http://localhost:11434",
            "https://ollama.example.com",
            "http://192.168.1.100:11434"
        ]

        for url in valid_urls:
            client = OllamaClient(url)
            assert client.endpoint_url == url

        # 無効なURLの場合の処理（実装で決定）
        invalid_urls = [
            "not-a-url",
            "ftp://invalid.com",
            "",
        ]

        for url in invalid_urls:
            with pytest.raises((ValueError, TypeError)):
                OllamaClient(url)

class TestOllamaIntegration:
    """Ollama統合機能のテスト"""

    @pytest.mark.asyncio
    async def test_create_ollama_client_from_settings(self):
        """設定からOllamaClientを作成するテスト"""
        from src.ollama_client import create_client_from_settings

        # モック設定
        mock_settings = Mock()
        mock_settings.endpoint_url = "http://test:11434"
        mock_settings.selected_model = "llama3.2:3b"

        client = create_client_from_settings(mock_settings)
        assert client.endpoint_url == "http://test:11434"
        assert client.model == "llama3.2:3b"

    def test_ollama_client_factory_with_no_settings(self):
        """設定がない場合のOllamaClient作成をテスト"""
        from src.ollama_client import create_client_from_settings

        # 設定がない場合
        with pytest.raises((ValueError, TypeError)):
            create_client_from_settings(None)

    @pytest.mark.asyncio
    async def test_ollama_health_check(self):
        """Ollamaヘルスチェック機能をテスト"""
        endpoint = "http://localhost:11434"
        client = OllamaClient(endpoint)

        # 成功ケース
        mock_response = Mock()
        mock_response.status_code = 200

        with patch('httpx.AsyncClient.get', return_value=mock_response):
            is_healthy = await client.health_check()
            assert is_healthy == True

        # 失敗ケース
        with patch('httpx.AsyncClient.get', side_effect=httpx.ConnectError("Connection failed")):
            is_healthy = await client.health_check()
            assert is_healthy == False

class TestOllamaExceptions:
    """Ollama例外クラスのテスト"""

    def test_ollama_connection_error(self):
        """OllamaConnectionError例外をテスト"""
        error = OllamaConnectionError("Test connection error")
        assert str(error) == "Test connection error"
        assert isinstance(error, Exception)

    def test_ollama_api_error(self):
        """OllamaAPIError例外をテスト"""
        error = OllamaAPIError("Test API error", status_code=500)
        assert "Test API error" in str(error)
        assert error.status_code == 500