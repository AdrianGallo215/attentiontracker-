import pytest
from server.session_manager import SessionManager


@pytest.fixture
def manager():
    return SessionManager()


def test_initial_state_is_inactive(manager):
    assert manager.is_active() is False


def test_start_activates_session(manager):
    manager.start("session-001")
    assert manager.is_active() is True


def test_start_stores_session_id(manager):
    manager.start("session-001")
    assert manager.get_current_session_id() == "session-001"


def test_start_when_already_active_raises(manager):
    manager.start("session-001")
    with pytest.raises(RuntimeError, match="already active"):
        manager.start("session-002")


def test_end_returns_session_object(manager):
    manager.start("session-001")
    session = manager.end()
    assert session.session_id == "session-001"


def test_end_deactivates_session(manager):
    manager.start("session-001")
    manager.end()
    assert manager.is_active() is False


def test_end_when_not_active_raises(manager):
    with pytest.raises(RuntimeError, match="No active session"):
        manager.end()


def test_get_session_id_when_inactive_returns_none(manager):
    assert manager.get_current_session_id() is None
