"""Ollama API統合クライアント"""

import httpx
from typing import Optional
from urllib.parse import urlparse

class OllamaConnectionError(Exception):
    """Ollama接続エラー"""
    pass

class OllamaAPIError(Exception):
    """Ollama APIエラー"""
    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code

class OllamaClient:
    """OllamaのREST APIクライアント"""

    def __init__(self, endpoint_url: str, model: str = "llama3.2:3b", system_prompt: str = ""):
        """
        OllamaClientを初期化

        Args:
            endpoint_url: OllamaサーバーのエンドポイントURL
            model: 使用するモデル名（デフォルト: llama3.2:3b）
            system_prompt: システムプロンプト（デフォルト: 空文字列）
        """
        if not endpoint_url or not isinstance(endpoint_url, str):
            raise ValueError("エンドポイントURLが無効です")

        # URL形式の簡単な検証
        parsed = urlparse(endpoint_url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError("エンドポイントURLの形式が無効です")

        if parsed.scheme not in ["http", "https"]:
            raise ValueError("HTTPまたはHTTPS URLが必要です")

        self.endpoint_url = endpoint_url.rstrip('/')
        self.model = model
        self.system_prompt = system_prompt

    async def chat(self, user_message: str) -> str:
        """
        Ollamaとチャットを行う

        Args:
            user_message: ユーザーからのメッセージ

        Returns:
            AIからの応答メッセージ

        Raises:
            OllamaConnectionError: 接続エラー
            OllamaAPIError: APIエラー
        """
        if not user_message or not isinstance(user_message, str):
            raise ValueError("ユーザーメッセージが無効です")

        # リクエストデータを構築
        request_data = {
            "model": self.model,
            "stream": False,
            "messages": [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.endpoint_url}/api/chat",
                    json=request_data
                )

                if response.status_code != 200:
                    raise OllamaAPIError(
                        f"APIエラー: {response.status_code} - {response.text}",
                        status_code=response.status_code
                    )

                # レスポンスを解析
                try:
                    data = response.json()
                    if "message" not in data or "content" not in data["message"]:
                        raise OllamaAPIError("レスポンス形式が無効です")

                    return data["message"]["content"]

                except (KeyError, ValueError) as e:
                    raise OllamaAPIError(f"レスポンスの解析に失敗しました: {str(e)}")

        except httpx.ConnectError as e:
            raise OllamaConnectionError(f"Ollamaサーバー({self.endpoint_url})に接続できません: {str(e)}")
        except httpx.TimeoutException as e:
            raise OllamaConnectionError(f"Ollamaサーバーへの接続がタイムアウトしました: {str(e)}")
        except httpx.HTTPStatusError as e:
            raise OllamaAPIError(f"HTTPエラー: {e.response.status_code}")

    async def health_check(self) -> bool:
        """
        Ollamaサーバーのヘルスチェックを行う

        Returns:
            サーバーが正常に動作している場合True
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.endpoint_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

def create_client_from_settings(settings) -> OllamaClient:
    """
    ServerSettingsからOllamaClientを作成

    Args:
        settings: ServerSettingsオブジェクト

    Returns:
        設定されたOllamaClient

    Raises:
        ValueError: 設定が無効な場合
    """
    if not settings or not getattr(settings, 'endpoint_url', None):
        raise ValueError("有効なOllamaエンドポイント設定が必要です")

    # システムプロンプトの処理: NULLまたはNoneの場合は空文字列に
    system_prompt = getattr(settings, 'system_prompt', None) or ""

    # モデル選択の処理: NULLまたはNoneの場合はデフォルトモデルを使用
    selected_model = getattr(settings, 'selected_model', None) or "llama3.2:3b"

    return OllamaClient(
        endpoint_url=settings.endpoint_url,
        model=selected_model,
        system_prompt=system_prompt
    )