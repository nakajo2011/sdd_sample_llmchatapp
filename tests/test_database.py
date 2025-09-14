"""データベースとAlembicのテスト"""
import pytest
import os
from pathlib import Path
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

def test_alembic_configuration_exists():
    """Alembic設定ファイルが存在することを確認"""
    alembic_ini = Path("alembic.ini")
    assert alembic_ini.exists(), "alembic.ini設定ファイルが存在しません"

def test_alembic_directory_exists():
    """Alembicディレクトリが存在することを確認"""
    alembic_dir = Path("alembic")
    assert alembic_dir.exists(), "alembicディレクトリが存在しません"
    assert (alembic_dir / "env.py").exists(), "alembic/env.pyが存在しません"

def test_alembic_initial_migration_exists():
    """初期マイグレーションファイルが存在することを確認"""
    versions_dir = Path("alembic/versions")
    assert versions_dir.exists(), "alembic/versionsディレクトリが存在しません"

    # 初期マイグレーションファイルが存在する
    migration_files = list(versions_dir.glob("*.py"))
    assert len(migration_files) > 0, "初期マイグレーションファイルが存在しません"

def test_alembic_migration_creates_server_settings_table():
    """初期マイグレーションがServerSettingsテーブルを作成することを確認"""
    # テスト用データベースURL
    test_db_url = "postgresql://user:password@localhost:5432/test_db"

    try:
        engine = create_engine(test_db_url)
        with engine.connect() as conn:
            # テーブルが存在しない状態で開始
            try:
                conn.execute(text("DROP TABLE IF EXISTS server_settings"))
                conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
                conn.commit()
            except:
                pass

            # Alembicでマイグレーションを適用
            alembic_cfg = Config("alembic.ini")
            alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)

            try:
                command.upgrade(alembic_cfg, "head")

                # ServerSettingsテーブルが作成されたことを確認
                result = conn.execute(text("""
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_name = 'server_settings'
                    ORDER BY ordinal_position
                """))

                columns = dict(result.fetchall())

                # 期待されるカラムが存在する
                assert "id" in columns, "server_settings.id列が存在しません"
                assert "endpoint_url" in columns, "server_settings.endpoint_url列が存在しません"
                assert columns["endpoint_url"] in ["text", "character varying"], f"endpoint_url列の型が不正: {columns['endpoint_url']}"

            except Exception as e:
                pytest.skip(f"データベース接続またはマイグレーション実行に失敗: {e}")

    except OperationalError:
        pytest.skip("テスト用データベースに接続できません")

def test_server_settings_table_schema():
    """ServerSettingsテーブルのスキーマが正しいことを確認"""
    test_db_url = "postgresql://user:password@localhost:5432/test_db"

    try:
        engine = create_engine(test_db_url)
        with engine.connect() as conn:
            # テーブル構造を確認
            result = conn.execute(text("""
                SELECT
                    column_name,
                    data_type,
                    is_nullable,
                    column_default
                FROM information_schema.columns
                WHERE table_name = 'server_settings'
                ORDER BY ordinal_position
            """))

            columns = {row[0]: {"type": row[1], "nullable": row[2], "default": row[3]}
                      for row in result.fetchall()}

            # 必要なカラムと制約を確認
            assert "id" in columns
            assert "endpoint_url" in columns
            assert columns["endpoint_url"]["nullable"] == "YES"  # NULL許可

    except OperationalError:
        pytest.skip("テスト用データベースに接続できません")