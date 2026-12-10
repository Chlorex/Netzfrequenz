"""Enable custom integration loading."""

import pytest


@pytest.fixture(autouse=True)
def custom_integrations(enable_custom_integrations):
    """Allow the integration under test."""
    yield
