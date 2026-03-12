import pytest
from server.app import app as flask_app, session_manager


@pytest.fixture
def app():
    flask_app.config["TESTING"] = True
    session_manager._session = None
    yield flask_app
    session_manager._session = None


@pytest.fixture
def client(app):
    return app.test_client()
