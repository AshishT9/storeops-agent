from src.repositories import order_repository


def test_reads_are_limited_to_the_customer(database):
    with database.transaction() as db:
        assert order_repository.find(db, "B200", "asha") is None
        assert order_repository.find(db, "B200", "ravi").item == "Ceramic mug"
        assert [o.id for o in order_repository.list_for_customer(db, "ravi")] == ["B200"]
