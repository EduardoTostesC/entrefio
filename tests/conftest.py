import pytest

from backend.store import Store


@pytest.fixture
def store(tmp_path):
    instance = Store(tmp_path / "sandbox.sqlite", tolerance=300)
    instance.initialize()
    return instance
