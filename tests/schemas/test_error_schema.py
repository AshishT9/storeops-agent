from src.schemas.error_schema import ErrorResponse


def test_error_body_has_exactly_the_documented_fields():
    assert set(ErrorResponse.model_fields) == {"code", "message", "correlation_id"}
