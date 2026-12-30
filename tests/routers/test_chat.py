def test_conversation_belongs_to_one_customer(client, as_customer):
    first = client.post("/chat", json={"message": "hi"}, headers=as_customer("asha"))
    assert first.status_code == 200 and first.json()["reply"] == "Done."
    body = {"message": "hi", "session_id": first.json()["session_id"]}
    assert client.post("/chat", json=body, headers=as_customer("asha")).status_code == 200
    assert client.post("/chat", json=body, headers=as_customer("ravi")).status_code == 404
