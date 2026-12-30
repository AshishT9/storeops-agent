import json
import logging

from src.utils.logging import JsonFormatter, correlation_id_var


def test_log_line_is_json_with_context():
    token = correlation_id_var.set("req-1")
    record = logging.makeLogRecord({"msg": "hi", "levelname": "INFO", "order_id": "A1"})
    line = json.loads(JsonFormatter("svc", "test").format(record))
    correlation_id_var.reset(token)
    assert line["severity"] == "INFO" and line["message"] == "hi"
    assert line["correlation_id"] == "req-1" and line["order_id"] == "A1"
    assert line["service"] == "svc" and line["env"] == "test"
