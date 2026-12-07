import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = BACKEND_DIR / "test_phase3_phase4.db"
if TEST_DB.exists():
    try:
        TEST_DB.unlink()
    except Exception:
        pass

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.migrations import run_safe_migrations
from app.models.transport import TransportJob

client = TestClient(app)


def run_phase3_and_phase4_tests():
    print("==================================================================", flush=True)
    print(" PHASE 3 & PHASE 4 VERIFICATION: VOICE ASSISTANT & LIVE TRACKING  ", flush=True)
    print("==================================================================", flush=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    run_safe_migrations(engine)

    # Register Farmer, Buyer, Transporter, and Unrelated User
    f_reg = client.post("/api/v1/auth/register", json={
        "username": "farmer_v3", "email": "farmer_v3@example.com", "password": "Password123!",
        "full_name": "Kisan Patel", "phone_number": "+919825100011", "role": "farmer",
        "district": "Ahmedabad", "village_or_taluka": "Sanand", "preferred_language": "gu"
    })
    assert f_reg.status_code == 201, f_reg.text
    f_token = f_reg.json()["access_token"]
    f_headers = {"Authorization": f"Bearer {f_token}"}

    b_reg = client.post("/api/v1/auth/register", json={
        "username": "buyer_v3", "email": "buyer_v3@example.com", "password": "Password123!",
        "full_name": "BioFuel Plant", "phone_number": "+919825100012", "role": "buyer",
        "district": "Ahmedabad", "factory_location": "Bavla GIDC", "preferred_language": "hi"
    })
    assert b_reg.status_code == 201, b_reg.text
    b_token = b_reg.json()["access_token"]
    b_headers = {"Authorization": f"Bearer {b_token}"}

    t_reg = client.post("/api/v1/auth/register", json={
        "username": "trans_v3", "email": "trans_v3@example.com", "password": "Password123!",
        "full_name": "Vikram Driver", "phone_number": "+919825100013", "role": "aggregator",
        "district": "Ahmedabad", "vehicle_type": "Tractor Trolley", "vehicle_number": "GJ-01-TR-9988"
    })
    assert t_reg.status_code == 201, t_reg.text
    t_token = t_reg.json()["access_token"]
    t_headers = {"Authorization": f"Bearer {t_token}"}

    u_reg = client.post("/api/v1/auth/register", json={
        "username": "stranger_v3", "email": "stranger_v3@example.com", "password": "Password123!",
        "full_name": "Unrelated Buyer", "phone_number": "+919825100014", "role": "buyer"
    })
    assert u_reg.status_code == 201
    u_headers = {"Authorization": f"Bearer {u_reg.json()['access_token']}"}

    # ------------------------------------------------------------------
    # PHASE 3: FARMER AI VOICE ASSISTANT
    # ------------------------------------------------------------------
    print("\n[1] Testing Gujarati Voice Listing Creation + Missing Info + Confirmation Gate...", flush=True)

    # Buyer should be blocked from Farmer Voice Assistant
    b_voice = client.post("/api/v1/voice/interpret", json={"transcript": "hello"}, headers=b_headers)
    assert b_voice.status_code == 403

    # Step 1: Farmer speaks Gujarati without price
    v1 = client.post("/api/v1/voice/interpret", json={
        "transcript": "મારી પાસે 5 ટન ઘઉંનો ભૂસો છે, તેની લિસ્ટિંગ બનાવવી છે.",
        "language": "gu"
    }, headers=f_headers)
    assert v1.status_code == 200, v1.text
    r1 = v1.json()
    assert r1["intent"] == "create_listing"
    assert r1["status"] == "needs_info"
    assert "price_per_unit" in r1["missing_fields"]
    assert r1["extracted_payload"]["material_type"] == "Wheat Straw"
    assert r1["extracted_payload"]["quantity"] == 5.0

    # Verify nothing was published yet
    listings_before = client.get("/api/v1/listings/my", headers=f_headers).json()
    assert len(listings_before) == 0

    # Step 2: Farmer replies with expected price -> pending_confirmation
    v2 = client.post("/api/v1/voice/interpret", json={
        "transcript": "2000 રૂપિયા",
        "language": "gu",
        "draft_action_id": r1["action_id"]
    }, headers=f_headers)
    assert v2.status_code == 200, v2.text
    r2 = v2.json()
    assert r2["status"] == "pending_confirmation"
    assert r2["requires_confirmation"] is True
    assert r2["extracted_payload"]["price_per_unit"] == 2000.0

    # Still NOT published before explicit confirmation!
    assert len(client.get("/api/v1/listings/my", headers=f_headers).json()) == 0

    # Step 3: Explicit confirmation publishes real listing
    vc = client.post(f"/api/v1/voice/confirm/{r2['action_id']}", json={"confirm": True}, headers=f_headers)
    assert vc.status_code == 200, vc.text
    assert vc.json()["status"] == "completed"
    listing_id = vc.json()["data"]["listing_id"]

    listings_after = client.get("/api/v1/listings/my", headers=f_headers).json()
    assert len(listings_after) == 1
    assert listings_after[0]["id"] == listing_id
    assert listings_after[0]["material_name"] == "Wheat Straw"
    assert listings_after[0]["price_per_unit"] == 2000.0
    print("  ✓ Gujarati voice listing draft, missing-price prompt, and confirmation gate verified")

    print("\n[2] Testing Hindi Voice Queries & Unclear Speech Handling...", flush=True)
    vh = client.post("/api/v1/voice/interpret", json={
        "transcript": "मेरे ऑफर दिखाओ",
        "language": "hi"
    }, headers=f_headers)
    assert vh.status_code == 200
    assert vh.json()["intent"] == "check_offers"

    v_unclear = client.post("/api/v1/voice/interpret", json={
        "transcript": "?",
        "language": "hi"
    }, headers=f_headers)
    assert v_unclear.status_code == 200
    assert v_unclear.json()["intent"] == "clarify"
    print("  ✓ Hindi voice queries and unclear speech fallback verified")

    # ------------------------------------------------------------------
    # PHASE 4: GOOGLE MAPS & LIVE TRANSPORTER GPS TRACKING
    # ------------------------------------------------------------------
    print("\n[3] Creating Order & Assigning Transporter for Live Tracking...", flush=True)
    offer_resp = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id,
        "quantity": 5.0,
        "offer_price_per_ton": 2000.0,
        "delivery_address": "Bavla GIDC, Ahmedabad"
    }, headers=b_headers)
    assert offer_resp.status_code == 201, offer_resp.text
    order_id = offer_resp.json()["id"]

    acc_resp = client.post(f"/api/v1/orders/{order_id}/accept-offer", headers=f_headers)
    assert acc_resp.status_code == 200, acc_resp.text

    jobs = client.get("/api/v1/transport/jobs", headers=t_headers).json()
    assert len(jobs) >= 1
    job_id = jobs[0]["id"]
    assert client.post(f"/api/v1/transport/jobs/{job_id}/accept", headers=t_headers).status_code == 200
    print(f"  ✓ Order #{order_id} and Transport Job #{job_id} ready")

    print("\n[4] Testing Permission Gate, Live GPS Updates, Pause/Resume & Access Control...", flush=True)
    # Starting without location permission must fail
    no_perm = client.post(f"/api/v1/transport/jobs/{job_id}/tracking/start", json={
        "location_permission_granted": False
    }, headers=t_headers)
    assert no_perm.status_code == 400

    # Start with location permission + initial coordinates
    start_resp = client.post(f"/api/v1/transport/jobs/{job_id}/tracking/start", json={
        "location_permission_granted": True,
        "lat": 22.9900, "lng": 72.3800,
        "pickup_lat": 22.9900, "pickup_lng": 72.3800,
        "delivery_lat": 22.8300, "delivery_lng": 72.3600
    }, headers=t_headers)
    assert start_resp.status_code == 200, start_resp.text
    assert start_resp.json()["tracking_active"] is True

    # Push live GPS coordinate
    gps_resp = client.post(f"/api/v1/transport/jobs/{job_id}/tracking/location", json={
        "lat": 22.9100, "lng": 72.3700, "accuracy_m": 12.5
    }, headers=t_headers)
    assert gps_resp.status_code == 200, gps_resp.text
    assert gps_resp.json()["current_lat"] == 22.9100
    assert gps_resp.json()["remaining_distance_km"] is not None
    assert gps_resp.json()["eta_minutes"] is not None

    # Farmer and Buyer can view; unrelated user gets 403
    f_track = client.get(f"/api/v1/transport/orders/{order_id}/tracking", headers=f_headers)
    b_track = client.get(f"/api/v1/transport/orders/{order_id}/tracking", headers=b_headers)
    u_track = client.get(f"/api/v1/transport/orders/{order_id}/tracking", headers=u_headers)
    assert f_track.status_code == 200 and f_track.json()["current_lat"] == 22.9100
    assert b_track.status_code == 200 and b_track.json()["vehicle_number"] == "GJ-01-TR-9988"
    assert u_track.status_code == 403

    # Pause & Resume
    assert client.post(f"/api/v1/transport/jobs/{job_id}/tracking/pause", headers=t_headers).status_code == 200
    paused_push = client.post(f"/api/v1/transport/jobs/{job_id}/tracking/location", json={"lat": 22.90, "lng": 72.37}, headers=t_headers)
    assert paused_push.status_code == 400
    assert client.post(f"/api/v1/transport/jobs/{job_id}/tracking/resume", headers=t_headers).status_code == 200
    print("  ✓ GPS permission gate, real coordinate updates, ETA, pause/resume & 403 privacy verified")

    print("\n[5] Testing Stale Location Detection & Auto-Stop on Delivery...", flush=True)
    db = SessionLocal()
    job_db = db.query(TransportJob).filter(TransportJob.id == job_id).first()
    job_db.last_location_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db.commit()
    db.close()

    stale_res = client.get(f"/api/v1/transport/orders/{order_id}/tracking", headers=f_headers).json()
    assert stale_res["is_stale"] is True
    assert "temporarily unavailable" in stale_res["stale_message"].lower()

    # Pickup & Deliver -> must automatically stop tracking
    assert client.post(f"/api/v1/transport/jobs/{job_id}/pickup", json={"actual_quantity": 5.0}, headers=t_headers).status_code == 200
    assert client.post(f"/api/v1/transport/jobs/{job_id}/deliver", json={"notes": "Delivered"}, headers=t_headers).status_code == 200

    final_track = client.get(f"/api/v1/transport/orders/{order_id}/tracking", headers=f_headers).json()
    assert final_track["tracking_active"] is False

    # Post-delivery GPS push must be rejected
    post_deliv_push = client.post(f"/api/v1/transport/jobs/{job_id}/tracking/location", json={"lat": 22.83, "lng": 72.36}, headers=t_headers)
    assert post_deliv_push.status_code == 400
    print("  ✓ Stale GPS warning & auto-stop on delivery verified")

    print("\n==================================================================", flush=True)
    print(" SUCCESS: ALL PHASE 3 & PHASE 4 TESTS PASSED 100%!                ", flush=True)
    print("==================================================================", flush=True)


if __name__ == "__main__":
    run_phase3_and_phase4_tests()
