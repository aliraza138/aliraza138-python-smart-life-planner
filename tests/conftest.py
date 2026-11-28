import pytest
from pathlib import Path
from database.db import init_db, connect

@pytest.fixture
def db_path(tmp_path):
    path=tmp_path/"test.sqlite"
    init_db(path)
    with connect(path) as conn:
        conn.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",("Test User","test@example.com","hashed"))
    return path

@pytest.fixture
def user_id(db_path):
    with connect(db_path) as conn:
        return conn.execute("SELECT id FROM users WHERE email=?",("test@example.com",)).fetchone()["id"]
