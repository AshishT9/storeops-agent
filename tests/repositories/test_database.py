import pytest

from src.repositories.database import Database
from src.utils.exceptions import UpstreamServiceError


def test_error_rolls_back(database, service):
    with pytest.raises(RuntimeError), database.transaction() as db:
        db.execute("DELETE FROM orders")
        raise RuntimeError
    assert len(service.list_orders("asha")) == 4


def test_database_itself_refuses_over_refund(database):
    with pytest.raises(UpstreamServiceError), database.transaction() as db:
        db.execute("UPDATE orders SET refunded_paise = total_paise + 1")


def test_unopenable_path_is_a_domain_error():
    with pytest.raises(UpstreamServiceError):
        Database("/no/such/folder/x.db")
