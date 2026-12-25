import pytest
from fastapi.testclient import TestClient

from crucible.app import app


@pytest.fixture
def client():
    return TestClient(app)
