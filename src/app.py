from fasthtml.common import *

# FastHTMLアプリケーションを作成（TailwindCSS CDNを含む）
app, rt = fast_app(
    hdrs=(
        Script(src="https://unpkg.com/htmx.org@1.9.6"),
        Link(rel="stylesheet", href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css"),
    )
)

@rt("/")
def get():
    """Hello Worldページ - Tailwind CSSでスタイル付き"""
    return Html(
        Head(
            Title("Llama Chat Application"),
            Meta(charset="utf-8"),
            Meta(name="viewport", content="width=device-width, initial-scale=1"),
        ),
        Body(
            Div(
                H1("🦙 Llama Chat Application", cls="text-4xl font-bold text-blue-600 mb-8 text-center"),
                P("FastHTML + Docker + PostgreSQL環境が正常に動作しています！", cls="text-lg text-gray-700 text-center mb-6"),
                Div(
                    P("✅ Docker Compose環境構築完了", cls="text-green-600 mb-2"),
                    P("✅ FastHTMLアプリケーション起動", cls="text-green-600 mb-2"),
                    P("✅ Tailwind CSSスタイル適用", cls="text-green-600 mb-2"),
                    P("✅ PostgreSQLデータベース準備", cls="text-green-600 mb-4"),
                    cls="bg-green-50 p-6 rounded-lg border border-green-200"
                ),
                P("次のステージ: 静的Webサイト（チャット・管理画面）", cls="text-sm text-gray-500 text-center mt-8"),
                cls="max-w-2xl mx-auto mt-16 p-8 bg-white rounded-lg shadow-lg"
            ),
            cls="min-h-screen bg-gray-100 py-8"
        )
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)