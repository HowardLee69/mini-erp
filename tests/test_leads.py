"""BUILD-SPEC §9 測試 6:lead convert 原子性——重複轉換不留孤兒 customer。"""
from app.repositories import customers as customer_repo


def test_convert_lead_then_second_convert_is_blocked(client, db):
    lead = client.post("/leads", json={"name": "測試線索", "source": "web"}).json()

    r1 = client.post(f"/leads/{lead['id']}/convert")
    assert r1.status_code == 201
    assert r1.json()["name"] == "測試線索"
    assert len(customer_repo.list_customers(db)) == 1

    r2 = client.post(f"/leads/{lead['id']}/convert")
    assert r2.status_code == 409
    assert r2.json()["detail"] == "lead_already_converted"
    assert len(customer_repo.list_customers(db)) == 1


def test_convert_nonexistent_lead_returns_404(client):
    r = client.post("/leads/999999/convert")
    assert r.status_code == 404


def test_convert_lead_with_type_company(client):
    lead = client.post("/leads", json={"name": "某公司窗口", "source": "web"}).json()

    r = client.post(f"/leads/{lead['id']}/convert", json={"type": "company"})
    assert r.status_code == 201
    assert r.json()["type"] == "company"


def test_convert_lead_without_type_defaults_individual(client):
    lead = client.post("/leads", json={"name": "某人", "source": "web"}).json()

    r = client.post(f"/leads/{lead['id']}/convert")
    assert r.status_code == 201
    assert r.json()["type"] == "individual"
