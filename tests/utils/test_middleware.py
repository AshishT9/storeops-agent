from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.utils.middleware import CorrelationIdMiddleware

app = FastAPI()
app.add_middleware(CorrelationIdMiddleware)


@app.get("/crash")
def crash():
    raise RuntimeError("secret detail")


def test_crash_is_contained_and_keeps_the_correlation_id():
    response = TestClient(app).get("/crash", headers={"X-Correlation-ID": "abc-1"})
    assert response.status_code == 500
    assert response.json()["correlation_id"] == response.headers["X-Correlation-ID"] == "abc-1"
    assert "secret detail" not in response.text


def test_unsafe_correlation_id_is_replaced():
    response = TestClient(app).get("/crash", headers={"X-Correlation-ID": "bad id {}"})
    assert response.headers["X-Correlation-ID"] != "bad id {}"
