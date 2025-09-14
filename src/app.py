from fasthtml.common import *
from src.routes import setup_routes

# FastHTMLアプリケーションを作成（TailwindCSS CDNを含む）
app, rt = fast_app(
    hdrs=(
        Script(src="https://unpkg.com/htmx.org@1.9.6"),
        Link(rel="stylesheet", href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css"),
    )
)

# ルート設定をセットアップ
setup_routes(rt)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)