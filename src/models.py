"""SQLAlchemyモデル定義"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class ServerSettings(Base):
    """サーバー設定テーブル"""
    __tablename__ = "server_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    endpoint_url = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)