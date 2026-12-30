import json

import pytest

from src.utils.exceptions import (
    ConfigError,
    NotFoundError,
    UpstreamServiceError,
    error_response,
)


@pytest.mark.parametrize(
    ("error", "status"), [(NotFoundError, 404), (UpstreamServiceError, 502), (ConfigError, 500)]
)
def test_each_error_has_its_status(error, status):
    assert error("x").status_code == status


def test_error_response_shape():
    response = error_response(404, "not_found", "Missing.")
    assert json.loads(response.body) == {
        "code": "not_found",
        "message": "Missing.",
        "correlation_id": "-",
    }
