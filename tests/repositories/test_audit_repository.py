from src.repositories import audit_repository


def test_events_keep_their_order(database):
    with database.transaction() as db:
        audit_repository.record(db, "first", {"n": 1})
        audit_repository.record(db, "second", {"n": 2})
        assert audit_repository.list_events(db) == [("first", {"n": 1}), ("second", {"n": 2})]
