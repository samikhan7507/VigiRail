def test_real_data_report(client):
    body = client.get("/api/real-data").json()
    assert len(body["models"]) == 3
    assert all(m["total_failures"] == 4 for m in body["models"].values())
