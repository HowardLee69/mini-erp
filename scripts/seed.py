"""[seed] 擬真香氛公司示範資料(BUILD-SPEC §8)。訂單/付款走 services(尊重防超賣、
價格快照、R-5 dispatch 等業務規則);純 CRUD 實體(顧客/線索/產品/供應商/備貨批)直接用
repositories——跟 routers 層同一個判準:有業務規則才經 services。
"""
import sys
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.infra.db import SessionLocal
from app.repositories import customers as customer_repo
from app.repositories import leads as lead_repo
from app.repositories import production as production_repo
from app.repositories import products as product_repo
from app.repositories import integration_logs as log_repo
from app.repositories import suppliers as supplier_repo
from app.schemas import OrderItemCreate
from app.services import orders as order_service
from app.services import payments as payment_service


def main() -> None:
    db = SessionLocal()
    try:
        # customers:1 company + 2 individual
        c_company = customer_repo.create_customer(
            db, type="company", name="馥郁香氛股份有限公司", contact_info="02-1234-5678"
        )
        c1 = customer_repo.create_customer(
            db, type="individual", name="林小姐", contact_info="0912-345-678"
        )
        c2 = customer_repo.create_customer(
            db, type="individual", name="陳先生", contact_info="0933-222-111"
        )

        # leads:1 qualified + 1 new
        lead_repo.create_lead(db, name="王小姐", source="instagram", status="qualified")
        lead_repo.create_lead(db, name="張先生", source="referral", status="new")

        # products
        p1 = product_repo.create_product(
            db, sku="DIFF-001", name="薰衣草擴香瓶", list_price=Decimal("450.00"), current_stock=30
        )
        p2 = product_repo.create_product(
            db, sku="OIL-001", name="茶樹精油 10ml", list_price=Decimal("280.00"), current_stock=50
        )
        p3 = product_repo.create_product(
            db, sku="DIFF-002", name="玫瑰擴香瓶", list_price=Decimal("480.00"), current_stock=20
        )
        product_repo.create_product(
            db, sku="OIL-002", name="尤加利精油 10ml", list_price=Decimal("260.00"), current_stock=40
        )

        # suppliers + supplier_batches(同 material 不同批:薰衣草精油兩批)
        s1 = supplier_repo.create_supplier(db, name="馨香原料行", contact_info="04-2222-3333")
        s2 = supplier_repo.create_supplier(
            db, name="綠境天然精油供應商", contact_info="07-8888-9999"
        )
        sb_lavender_1 = supplier_repo.create_supplier_batch(
            db, supplier_id=s1.id, material_name="薰衣草精油", batch_no="LAV-2026-06",
            received_date=date(2026, 6, 15),
        )
        supplier_repo.create_supplier_batch(
            db, supplier_id=s1.id, material_name="薰衣草精油", batch_no="LAV-2026-07",
            received_date=date(2026, 7, 1),
        )
        supplier_repo.create_supplier_batch(
            db, supplier_id=s2.id, material_name="茶樹精油原料", batch_no="TT-2026-06",
            received_date=date(2026, 6, 20),
        )
        sb_rose = supplier_repo.create_supplier_batch(
            db, supplier_id=s2.id, material_name="玫瑰精油原料", batch_no="ROSE-2026-07",
            received_date=date(2026, 7, 5),
        )
        db.commit()

        # 備貨批(make-to-stock,order_id=None)+ 用料明細
        stock_batch = production_repo.create_production_batch(
            db, order_id=None, product_id=p1.id, quantity=30, formula_version="v1",
            batch_date=date(2026, 7, 2),
        )
        production_repo.create_batch_material(
            db, production_batch_id=stock_batch.id, supplier_batch_id=sb_lavender_1.id,
            quantity_used=Decimal("6.000"),
        )
        db.commit()

        # orders:1 paid + 1 pending 未付 + 1 客製(觸發 R-5 自動建生產批)
        order_paid = order_service.place_order(
            db, customer_id=c1.id, items=[OrderItemCreate(product_id=p1.id, qty=2)], custom=False
        )
        order_service.place_order(
            db, customer_id=c2.id, items=[OrderItemCreate(product_id=p2.id, qty=3)], custom=False
        )
        order_custom = order_service.place_order(
            db, customer_id=c_company.id, items=[OrderItemCreate(product_id=p3.id, qty=1)],
            custom=True,
        )

        # 客製訂單觸發的生產批,補上用料明細(demo 追溯用)
        custom_batch = next(
            b for b in production_repo.list_production_batches(db)
            if b.order_id == order_custom.id
        )
        production_repo.create_batch_material(
            db, production_batch_id=custom_batch.id, supplier_batch_id=sb_rose.id,
            quantity_used=Decimal("2.500"),
        )
        db.commit()

        # payments:1 正常(全額)+ 1 金額短少(對帳 job 之後會標 underpaid)
        now = datetime.now(timezone.utc)
        payment_service.handle_payment_webhook(
            db, gateway_txn_id="seed-pay-1", order_id=order_paid.id,
            amount=order_paid.total_amount, method="credit_card", paid_at=now,
        )
        payment_service.handle_payment_webhook(
            db, gateway_txn_id="seed-pay-2", order_id=order_custom.id,
            amount=order_custom.total_amount - Decimal("50.00"), method="bank_transfer", paid_at=now,
        )

        # --- bulk demo data(讓 dashboard 像真實系統:更多客戶/產品/線索/供應商/訂單)---
        extra_customers = [
            customer_repo.create_customer(db, type=t, name=n, contact_info=ci)
            for t, n, ci in [
                ("company", "沁蘭生技有限公司", "02-2765-4321"),
                ("individual", "黃先生", "0955-100-200"),
                ("individual", "吳小姐", "0921-333-444"),
                ("company", "自然美學股份有限公司", "03-456-7890"),
                ("individual", "劉先生", "0988-777-666"),
                ("individual", "蔡小姐", "0910-222-888"),
                ("company", "香氣生活館", "04-2200-1199"),
                ("individual", "鄭小姐", "0966-555-123"),
            ]
        ]
        extra_products = [
            product_repo.create_product(db, sku=sku, name=nm, list_price=Decimal(pr), current_stock=st)
            for sku, nm, pr, st in [
                ("DIFF-003", "檀香擴香瓶", "520.00", 60),
                ("OIL-003", "薄荷精油 10ml", "240.00", 80),
                ("OIL-004", "甜橙精油 10ml", "220.00", 75),
                ("DIFF-004", "雪松擴香瓶", "460.00", 55),
                ("SOAP-001", "手工精油皂", "180.00", 90),
                ("CAND-001", "香氛蠟燭", "390.00", 65),
            ]
        ]
        for nm, src, st in [
            ("周小姐", "facebook", "new"), ("孫先生", "google", "contacted"),
            ("錢小姐", "referral", "qualified"), ("趙先生", "instagram", "new"),
            ("郭先生", "event", "qualified"), ("何小姐", "website", "contacted"),
        ]:
            lead_repo.create_lead(db, name=nm, source=src, status=st)
        for nm, ci in [("東方草本原料行", "05-1234-000"), ("純淨萃取供應商", "06-9876-543")]:
            supplier_repo.create_supplier(db, name=nm, contact_info=ci)
        db.commit()

        # bulk 訂單 + 付款(多筆,涵蓋 matched / underpaid / 未付;部分客製觸發生產批)
        all_customers = [c_company, c1, c2] + extra_customers
        order_products = [p1, p2, p3] + extra_products
        for i, cust in enumerate(all_customers):
            prod = order_products[i % len(order_products)]
            o = order_service.place_order(
                db, customer_id=cust.id,
                items=[OrderItemCreate(product_id=prod.id, qty=1 + (i % 2))],
                custom=(i % 5 == 0),
            )
            if i % 3 != 0:  # 約 2/3 有付款,其餘留未付
                amount = o.total_amount if i % 3 == 1 else o.total_amount - Decimal("20.00")
                payment_service.handle_payment_webhook(
                    db, gateway_txn_id=f"seed-bulk-{o.id}", order_id=o.id,
                    amount=amount, method="credit_card", paid_at=now,
                )
        db.commit()

        # --- demo extras(dashboard 展示用):補齊 5 種對帳狀態 + 一筆 failed integration_log ---
        # overpaid:新訂單付超額(actual > total → overpaid)
        order_over = order_service.place_order(
            db, customer_id=c1.id, items=[OrderItemCreate(product_id=p2.id, qty=1)], custom=False
        )
        payment_service.handle_payment_webhook(
            db, gateway_txn_id="seed-pay-over", order_id=order_over.id,
            amount=order_over.total_amount + Decimal("30.00"), method="credit_card", paid_at=now,
        )
        # orphan_payment:order_id=None 的孤兒入帳(只記款、不指向訂單)
        payment_service.handle_payment_webhook(
            db, gateway_txn_id="seed-pay-orphan", order_id=None,
            amount=Decimal("150.00"), method="bank_transfer", paid_at=now,
        )
        # failed integration_log(retry demo):模擬客製單的生產派工失敗(action_type 對齊真實派工才可 retry)
        failed_log = log_repo.create_log(
            db, source_type="order", source_id=order_custom.id,
            action_type="production_batch.create", target_type="production_batch", status="failed",
        )
        log_repo.mark_failed(db, failed_log.id, "模擬下游逾時(demo)")
        db.commit()
    finally:
        db.close()
    print("seed done")


if __name__ == "__main__":
    main()
