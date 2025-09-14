"""データベース接続とセッション管理"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.models import Base

# データベース URL を環境変数から取得
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://llamachat:password123@db:5432/llamachat")

# SQLAlchemy エンジンを作成
engine = create_engine(DATABASE_URL)

# セッションメーカーを作成
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_session():
    """データベースセッションを取得"""
    session = SessionLocal()
    try:
        return session
    except Exception:
        session.close()
        raise

def init_db():
    """データベースを初期化（テーブル作成）"""
    Base.metadata.create_all(bind=engine)