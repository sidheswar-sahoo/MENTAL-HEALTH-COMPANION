"""
Basic smoke tests for the AI-Based Mental Health & Wellness Companion.
Run with: pytest tests/
"""
import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app, db as _db


@pytest.fixture
def app():
    app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


def test_landing_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Wellness Companion" in resp.data or b"Mitra" in resp.data


def test_register_and_login_flow(client):
    resp = client.post("/register", data={
        "name": "Test Student",
        "email": "test@student.edu",
        "password": "password123",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Dashboard" in resp.data or b"week" in resp.data.lower()


def test_resources_page_public(client):
    resp = client.get("/resources/")
    assert resp.status_code == 200


def test_sentiment_analysis_positive():
    from app.sentiment import analyze_sentiment
    result = analyze_sentiment("I feel really happy and grateful today!")
    assert result["label"] == "Positive"
    assert result["risk_flag"] is False


def test_sentiment_analysis_risk_flag():
    from app.sentiment import analyze_sentiment
    result = analyze_sentiment("I feel hopeless and want to die.")
    assert result["risk_flag"] is True


def test_chatbot_crisis_response():
    from app.chatbot import generate_reply
    result = generate_reply("I want to die")
    assert result["intent"] == "crisis"
    assert "counselor" in result["reply"].lower() or "helpline" in result["reply"].lower()


def test_chatbot_greeting_response():
    from app.chatbot import generate_reply
    result = generate_reply("hello there")
    assert result["intent"] == "greeting"
