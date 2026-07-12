"""BUILD-SPEC §9 測試 7:R-3 雙向追溯,兩個 endpoint 結果要互相一致。"""
from datetime import date
from decimal import Decimal

from app.repositories import production as production_repo
from app.repositories import products, suppliers as supplier_repo


def test_traceability_bidirectional_consistent(client, db):
    supplier = supplier_repo.create_supplier(db, name="測試供應商")
    supplier_batch = supplier_repo.create_supplier_batch(
        db, supplier_id=supplier.id, material_name="測試原料", batch_no="TB-1",
        received_date=date(2026, 7, 1),
    )
    product = products.create_product(
        db, sku="TR-1", name="瓶F", list_price=Decimal("100.00"), current_stock=10
    )
    production_batch = production_repo.create_production_batch(
        db, order_id=None, product_id=product.id, quantity=10, formula_version="v1",
        batch_date=date(2026, 7, 2),
    )
    production_repo.create_batch_material(
        db, production_batch_id=production_batch.id, supplier_batch_id=supplier_batch.id,
        quantity_used=Decimal("1.000"),
    )
    db.commit()

    r1 = client.get(f"/supplier-batches/{supplier_batch.id}/production-batches")
    assert r1.status_code == 200
    assert [b["id"] for b in r1.json()] == [production_batch.id]

    r2 = client.get(f"/production-batches/{production_batch.id}/supplier-batches")
    assert r2.status_code == 200
    assert [b["id"] for b in r2.json()] == [supplier_batch.id]


def test_traceability_missing_supplier_batch_returns_404(client):
    r = client.get("/supplier-batches/999999/production-batches")
    assert r.status_code == 404
