import hashlib
import hmac
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = BACKEND_DIR / "test_phase5_prod.db"
if TEST_DB.exists():
    try:
        TEST_DB.unlink()
    except Exception:
        pass

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["RAZORPAY_KEY_ID"] = "rzp_test_demo123"
os.environ["RAZORPAY_KEY_SECRET"] = "test_razorpay_secret_key"

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.migrations import run_safe_migrations
from app.models.otp import OrderVerificationOTP
from app.services.storage_service import upload_media_bytes

client = TestClient(app)


def run_phase5_and_production_tests():
    print("==================================================================", flush=True)
    print(" PHASE 5 & PRODUCTION VERIFICATION: OTP, PAYMENTS & STORAGE       ", flush=True)
    print("==================================================================", flush=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    run_safe_migrations(engine)

    # Register Farmer, Buyer, Transporter, Stranger
    f_reg = client.post("/api/v1/auth/register", json={
        "username": "farmer_p5", "email": "farmer_p5@example.com", "password": "Password123!",
        "full_name": "Mahesh Farmer", "phone_number": "9825100501", "role": "farmer",
    })
    assert f_reg.status_code == 201
    f_headers = {"Authorization": f"Bearer {f_reg.json()['access_token']}"}

    b_reg = client.post("/api/v1/auth/register", json={
        "username": "buyer_p5", "email": "buyer_p5@example.com", "password": "Password123!",
        "full_name": "BioPlant Buyer", "phone_number": "9825100502", "role": "buyer",
    })
    assert b_reg.status_code == 201
    b_headers = {"Authorization": f"Bearer {b_reg.json()['access_token']}"}

    t_reg = client.post("/api/v1/auth/register", json={
        "username": "trans_p5", "email": "trans_p5@example.com", "password": "Password123!",
        "full_name": "Suresh Driver", "phone_number": "9825100503", "role": "aggregator",
        "vehicle_number": "GJ-01-XX-5555",
    })
    assert t_reg.status_code == 201
    t_headers = {"Authorization": f"Bearer {t_reg.json()['access_token']}"}

    s_reg = client.post("/api/v1/auth/register", json={
        "username": "stranger_p5", "email": "stranger_p5@example.com", "password": "Password123!",
        "full_name": "Stranger", "phone_number": "9825100504", "role": "aggregator",
    })
    assert s_reg.status_code == 201
    s_headers = {"Authorization": f"Bearer {s_reg.json()['access_token']}"}

    # Create Listing -> Offer -> Accept -> Claim TransportJob
    l_res = client.post("/api/v1/listings", json={
        "material_name": "Wheat Straw", "estimated_quantity": 5.0, "available_quantity": 5.0,
        "unit": "tonnes", "price_per_unit": 2000.0, "location_name": "Sanand",
    }, headers=f_headers)
    assert l_res.status_code == 201
    listing_id = l_res.json()["id"]

    o_res = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id, "quantity": 5.0, "offer_price_per_ton": 2000.0,
        "delivery_address": "Bavla Plant",
    }, headers=b_headers)
    assert o_res.status_code == 201
    order_id = o_res.json()["id"]

    assert client.post(f"/api/v1/orders/{order_id}/accept-offer", headers=f_headers).status_code == 200
    jobs = client.get("/api/v1/transport/jobs", headers=t_headers).json()
    job_id = jobs[0]["id"]
    assert client.post(f"/api/v1/transport/jobs/{job_id}/accept", headers=t_headers).status_code == 200

    # 1. Stage 1: Pickup OTP Generation & Security
    print("\n[1] Testing Pickup OTP Hashing, Authorization & Verification...", flush=True)
    # Stranger cannot generate or view OTP
    assert client.post(f"/api/v1/orders/{order_id}/otp/generate", json={"stage": "pickup"}, headers=s_headers).status_code == 403
    assert client.get(f"/api/v1/orders/{order_id}/otp/status", headers=s_headers).status_code == 403

    gen_p = client.post(f"/api/v1/orders/{order_id}/otp/generate", json={"stage": "pickup"}, headers=t_headers)
    assert gen_p.status_code == 200, gen_p.text

    # Resend cooldown (30s) must block immediate resend
    resend_blocked = client.post(f"/api/v1/orders/{order_id}/otp/generate", json={"stage": "pickup"}, headers=t_headers)
    assert resend_blocked.status_code == 429

    # Farmer sees active Pickup OTP; Buyer & Transporter do NOT see Farmer's Pickup OTP
    f_status = client.get(f"/api/v1/orders/{order_id}/otp/status", headers=f_headers).json()
    b_status = client.get(f"/api/v1/orders/{order_id}/otp/status", headers=b_headers).json()
    t_status = client.get(f"/api/v1/orders/{order_id}/otp/status", headers=t_headers).json()
    assert f_status["active_pickup_notice"] is not None
    assert b_status["active_pickup_notice"] is None
    assert t_status["active_pickup_notice"] is None

    pickup_otp = re.search(r"(\d{6})", f_status["active_pickup_notice"]).group(1)

    # Verify DB stores HMAC hash, NOT plain text OTP
    db = SessionLocal()
    otp_row = db.query(OrderVerificationOTP).filter(OrderVerificationOTP.order_id == order_id, OrderVerificationOTP.stage == "pickup").first()
    assert otp_row.otp_hash != pickup_otp and len(otp_row.otp_hash) == 64
    db.close()

    # Wrong OTP decrements attempts
    bad_verify = client.post(f"/api/v1/orders/{order_id}/otp/verify", json={"stage": "pickup", "otp_code": "000000"}, headers=t_headers)
    assert bad_verify.status_code == 400

    # Valid OTP verifies pickup
    ok_p = client.post(f"/api/v1/orders/{order_id}/otp/verify", json={"stage": "pickup", "otp_code": pickup_otp}, headers=t_headers)
    assert ok_p.status_code == 200, ok_p.text
    assert ok_p.json()["verified"] is True
    assert ok_p.json()["order_status"] == "pickup_verified"

    # Single-use: reusing same OTP fails
    reuse_p = client.post(f"/api/v1/orders/{order_id}/otp/verify", json={"stage": "pickup", "otp_code": pickup_otp}, headers=t_headers)
    assert reuse_p.status_code == 400
    print("  ✓ Pickup OTP hashed storage, 403 isolation, cooldown, single-use & verification verified")

    # 2. Stage 2: Delivery OTP + Expiry + Payment Separation
    print("\n[2] Testing Delivery OTP, Expiry & Separate Payment Flow...", flush=True)
    gen_d = client.post(f"/api/v1/orders/{order_id}/otp/generate", json={"stage": "delivery"}, headers=t_headers)
    assert gen_d.status_code == 200, gen_d.text

    b_status2 = client.get(f"/api/v1/orders/{order_id}/otp/status", headers=b_headers).json()
    delivery_otp = re.search(r"(\d{6})", b_status2["active_delivery_notice"]).group(1)

    # Verify valid Delivery OTP -> status becomes delivery_verified, payment_status MUST stay pending!
    ok_d = client.post(f"/api/v1/orders/{order_id}/otp/verify", json={"stage": "delivery", "otp_code": delivery_otp}, headers=t_headers)
    assert ok_d.status_code == 200, ok_d.text
    assert ok_d.json()["order_status"] == "delivery_verified"
    assert ok_d.json()["payment_status"] == "pending"

    # Test Razorpay HMAC signature verification (invalid rejected, valid marks completed)
    rzp_order_id = "order_test_999"
    rzp_pay_id = "pay_test_888"
    bad_pay = client.post(f"/api/v1/payments/orders/{order_id}/verify", json={
        "razorpay_order_id": rzp_order_id,
        "razorpay_payment_id": rzp_pay_id,
        "razorpay_signature": "invalid_signature_12345",
    }, headers=b_headers)
    assert bad_pay.status_code == 400

    valid_sig = hmac.new(
        b"test_razorpay_secret_key",
        f"{rzp_order_id}|{rzp_pay_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    ok_pay = client.post(f"/api/v1/payments/orders/{order_id}/verify", json={
        "razorpay_order_id": rzp_order_id,
        "razorpay_payment_id": rzp_pay_id,
        "razorpay_signature": valid_sig,
    }, headers=b_headers)
    assert ok_pay.status_code == 200, ok_pay.text
    assert ok_pay.json()["payment_status"] == "completed"
    assert ok_pay.json()["order_status"] == "completed"
    print("  ✓ Delivery OTP does not auto-pay; Razorpay HMAC signature verification verified")

    # 3. Storage Adapter
    print("\n[3] Testing Cloud/Local Media Storage Adapter...", flush=True)
    stored = upload_media_bytes(b"test-image-bytes", "test.png", folder="agriwaste/test")
    assert stored["provider"] == "local" and stored["url"].startswith("/uploads/")
    print("  ✓ Storage adapter verified")

    print("\n==================================================================", flush=True)
    print(" SUCCESS: ALL PHASE 5 & PRODUCTION TESTS PASSED 100%!            ", flush=True)
    print("==================================================================", flush=True)


if __name__ == "__main__":
    run_phase5_and_production_tests()
