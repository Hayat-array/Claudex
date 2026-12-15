"""Serverless deployment tests (no live services or secrets)."""
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

def test_vercel_entrypoint_and_paths():
    config = json.loads((ROOT / "vercel.json").read_text())
    assert config["builds"][0]["src"] == "api/index.py"
    assert config["routes"][0]["dest"] == "/api/index.py"
    assert (ROOT / "static/index.html").exists()
    assert (ROOT / ".python-version").read_text().strip() == "3.12"

def test_serverless_startup_without_api_keys():
    env = os.environ.copy()
    for key in ("GROQ_API_KEY", "MONGODB_URI", "SECRET_KEY"):
        env.pop(key, None)
    env["VERCEL"] = "1"
    result = subprocess.run(
        [sys.executable, "-c", """from api.index import app
client = app.test_client()
assert client.get('/').status_code == 200
assert client.get('/css/style.css').status_code == 200
assert client.get('/api/health').status_code == 200
assert client.post('/api/auth/signup', json={'username':'tester','password':'abcdef'}).status_code == 503
assert client.post('/api/upload').status_code == 503
assert client.post('/api/chat', json={'query':'hello'}).status_code == 503
assert app.config['DEBUG'] is False
assert app.test_client().get('/').headers['X-Content-Type-Options'] == 'nosniff'
"""],
        env=env, cwd=ROOT, capture_output=True, text=True, timeout=35,
    )
    assert result.returncode == 0, result.stdout + result.stderr

def test_serverless_groq_chat_contract():
    os.environ["VERCEL"] = "1"
    from api.index import app
    from routes import chat as chat_module
    from config import config
    with patch.object(config.llm, "GROQ_API_KEY", "test-key"):
        with patch("requests.post") as post:
            response = post.return_value
            response.json.return_value = {"choices":[{"message":{"content":"Hello!"}}]}
            r = app.test_client().post("/api/chat", json={"query":"hello"})
            assert r.status_code == 200
            body = r.get_json()
            assert body["response"] == "Hello!"
            assert body["route"] == "direct_llm"
            assert body["session_id"]
            assert post.call_args.kwargs["timeout"] <= 30
