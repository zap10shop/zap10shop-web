"""Stamp Alembic to head on existing database."""
from sqlalchemy import create_engine, text
from alembic.config import Config
from alembic import command

engine = create_engine("sqlite:///./zap10shop.db")
with engine.begin() as conn:
    conn.execute(text(
        "CREATE TABLE IF NOT EXISTS alembic_version "
        "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
    ))
    conn.execute(text("DELETE FROM alembic_version"))

config = Config("alembic.ini")
command.stamp(config, "head")
print("Alembic stamped to head OK")
