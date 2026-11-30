import os, tempfile
os.environ["DIAGNOGEN_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["DIAGNOGEN_RATE_LIMIT"] = "100000"
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import db
from app.security import hash_password

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        with db.conn() as k:
            k.execute("INSERT OR IGNORE INTO users(email,full_name,password_hash,role) VALUES(?,?,?, 'admin')",
                      ("admin@diagnogen.in", "Admin", hash_password("Admin@2026")))
        yield c

@pytest.fixture(scope="session")
def token(client):
    client.post("/api/v1/auth/register", json={"email": "user1@test.in", "full_name": "Test User", "password": "Passw0rd!"})
    return client.post("/api/v1/auth/login", json={"email": "user1@test.in", "password": "Passw0rd!"}).json()["access_token"]

@pytest.fixture(scope="session")
def H(token):
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="session")
def AH(client):
    t = client.post("/api/v1/auth/login", json={"email": "admin@diagnogen.in", "password": "Admin@2026"}).json()["access_token"]
    return {"Authorization": f"Bearer {t}"}
