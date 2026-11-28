import os
import sys
from pathlib import Path

# Add backend directory to sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Use isolated test database
TEST_DB = BACKEND_DIR / "test_milestone1.db"
if TEST_DB.exists():
    try:
        TEST_DB.unlink()
    except Exception:
        pass

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models.user import User, UserRole
from app.models.listing import WasteListing, ListingStatus
from app.models.fleet import VerificationStatus
from app.models.order import OrderStatus

client = TestClient(app)


def test_milestone1_full():
    print("==================================================================", flush=True)
    print(" MILESTONE 1 VERIFICATION: CORE TRANSACTION RELIABILITY & FLEET   ", flush=True)
    print("==================================================================", flush=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # 1. Register Users across roles
    print("\n[1] Registering Farmer, Buyer, Transporter, and Admin...", flush=True)
    farmer_resp = client.post("/api/v1/auth/register", json={
        "username": "ramesh_patel",
        "email": "ramesh@example.com",
        "password": "Password123!",
        "full_name": "Ramesh Patel",
        "phone_number": "+919825000001",
        "role": "farmer",
        "farm_village": "Sanand",
        "district": "Ahmedabad",
        "preferred_language": "gu"
    })
    assert farmer_resp.status_code == 201
    farmer_token = farmer_resp.json()["access_token"]
    farmer_id = farmer_resp.json()["user"]["id"]
    assert farmer_resp.json()["user"]["preferred_language"] == "gu"
    print("  ✓ Farmer registered with Gujarati language preference", flush=True)

    buyer_resp = client.post("/api/v1/auth/register", json={
        "username": "mihir_buyer",
        "email": "mihir@example.com",
        "password": "Password123!",
        "full_name": "Mihir Shah",
        "phone_number": "+919825000002",
        "role": "buyer",
        "company_name": "Gujarat Ambuja Exports",
        "industry_type": "Biomass Starch Plant",
        "district": "Ahmedabad"
    })
    assert buyer_resp.status_code == 201
    buyer_token = buyer_resp.json()["access_token"]
    buyer_id = buyer_resp.json()["user"]["id"]
    print("  ✓ Buyer registered successfully", flush=True)

    trans_resp = client.post("/api/v1/auth/register", json={
        "username": "abhishek_trans",
        "email": "abhishek@example.com",
        "password": "Password123!",
        "full_name": "Abhishek Yadav",
        "phone_number": "+919825000003",
        "role": "transporter",
        "vehicle_type": "10-Ton Truck",
        "vehicle_number": "GJ-01-XX-9999",
        "district": "Ahmedabad"
    })
    assert trans_resp.status_code == 201
    trans_token = trans_resp.json()["access_token"]
    trans_id = trans_resp.json()["user"]["id"]
    print("  ✓ Transporter registered with vehicle plate GJ-01-XX-9999", flush=True)

    # Provision Admin
    db = SessionLocal()
    from app.core.security import hash_password
    admin_user = User(
        username="system_admin",
        email="admin@agriwaste.org",
        hashed_password=hash_password("AdminSecure2026!"),
        full_name="Platform Moderator",
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(admin_user)
    db.commit()
    admin_login = client.post("/api/v1/auth/login", json={
        "username_or_email": "admin@agriwaste.org",
        "password": "AdminSecure2026!"
    })
    admin_token = admin_login.json()["access_token"]
    print("  ✓ System Admin provisioned and authenticated", flush=True)

    # 2. Test Language Setting Update (Module 1)
    print("\n[2] Testing Persistent Language Setting Update...", flush=True)
    lang_patch = client.patch(
        "/api/v1/auth/language",
        json={"preferred_language": "hi"},
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert lang_patch.status_code == 200
    assert lang_patch.json()["preferred_language"] == "hi"

    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {farmer_token}"})
    assert me_resp.json()["preferred_language"] == "hi"
    print("  ✓ Language preference updated to Hindi and persisted in backend profile", flush=True)

    # 3. Create Farmer Listing
    print("\n[3] Creating Crop Residue Listing with Inventory...", flush=True)
    listing_resp = client.post("/api/v1/listings", json={
        "material_name": "Rice Husk",
        "estimated_quantity": 20.0,
        "available_quantity": 20.0,
        "unit": "tonnes",
        "price_per_unit": 1500.0,
        "location_name": "Sanand, Ahmedabad, Gujarat",
        "storage_type": "Dry Covered Shed",
        "moisture_condition": "Low / 10%"
    }, headers={"Authorization": f"Bearer {farmer_token}"})
    assert listing_resp.status_code == 201
    listing_id = listing_resp.json()["id"]
    print(f"  ✓ Listing #{listing_id} created: 20.0 Tonnes Rice Husk @ Rs.1500/T", flush=True)

    # 4. Test Direct Buyer Offer & Atomic Inventory Reservation
    print("\n[4] Testing Direct Purchase Offer ('Express Interest') & Stock Reservation...", flush=True)
    # Reject excessive quantity
    excess_resp = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id,
        "quantity": 25.0,  # Exceeds 20.0
        "offer_price_per_ton": 1550.0,
        "delivery_address": "Gujarat Ambuja Plant, Ahmedabad"
    }, headers={"Authorization": f"Bearer {buyer_token}"})
    assert excess_resp.status_code == 400
    print("  ✓ Over-allocation rejected with HTTP 400: Stock limit enforced", flush=True)

    # Valid direct offer for 10 Tonnes
    offer_resp = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id,
        "quantity": 10.0,
        "offer_price_per_ton": 1550.0,
        "delivery_address": "Gujarat Ambuja Plant, Ahmedabad"
    }, headers={"Authorization": f"Bearer {buyer_token}"})
    assert offer_resp.status_code == 201
    order_data = offer_resp.json()
    order_id = order_data["id"]
    assert order_data["status"] == "offer_sent"
    assert order_data["total_quantity"] == 10.0
    assert order_data["total_amount"] == 15500.0
    print(f"  ✓ Direct Offer created: Order #{order_id} in 'offer_sent' status", flush=True)

    # Verify inventory was atomically decremented to 10.0 and status is partially_reserved
    listing_check = client.get(f"/api/v1/listings/{listing_id}").json()
    assert listing_check["available_quantity"] == 10.0
    assert listing_check["status"] == "partially_reserved"
    print("  ✓ Listing stock safely reserved: 20.0 -> 10.0 Tonnes (Status: partially_reserved)", flush=True)

    # 5. Test State Machine Transition Restrictions
    print("\n[5] Testing Order State Machine Transition Validation...", flush=True)
    # Cannot jump from offer_sent directly to completed or delivered
    illegal_skip = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "completed"},
        headers={"Authorization": f"Bearer {buyer_token}"}
    )
    assert illegal_skip.status_code == 400
    print("  ✓ Invalid status skip directly to 'completed' properly blocked (HTTP 400)", flush=True)

    # Unauthorized user cannot accept offer
    unauth_accept = client.post(
        f"/api/v1/orders/{order_id}/accept-offer",
        headers={"Authorization": f"Bearer {buyer_token}"}  # Buyer cannot accept their own offer
    )
    assert unauth_accept.status_code == 403
    print("  ✓ Unauthorized actor blocked from accepting offer (HTTP 403)", flush=True)

    # 6. Farmer Accepts Offer -> Transport Job Auto-Dispatched
    print("\n[6] Farmer Accepts Offer -> Transport Job Auto-Dispatched...", flush=True)
    accept_resp = client.post(
        f"/api/v1/orders/{order_id}/accept-offer",
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert accept_resp.status_code == 200
    assert accept_resp.json()["status"] == "transport_pending"
    print(f"  ✓ Offer #{order_id} accepted by Farmer! Status moved to 'transport_pending'", flush=True)

    # Verify audit history
    order_with_history = client.get(f"/api/v1/orders/{order_id}", headers={"Authorization": f"Bearer {farmer_token}"}).json()
    actions = [h["action"] for h in order_with_history["status_history"]]
    assert "offer_created" in actions
    assert "farmer_accepted_offer" in actions
    print("  ✓ Audit trail logged all lifecycle transitions with actor details", flush=True)

    # 7. Transporter Discovers & Accepts Transport Job
    print("\n[7] Transporter Discovers and Accepts Assigned Transport Job...", flush=True)
    jobs_resp = client.get("/api/v1/transport/jobs", headers={"Authorization": f"Bearer {trans_token}"})
    assert jobs_resp.status_code == 200
    jobs = jobs_resp.json()
    assert len(jobs) >= 1
    job_id = jobs[0]["id"]
    assert jobs[0]["order_id"] == order_id
    print(f"  ✓ Transporter found auto-dispatched Job #{job_id} for Order #{order_id}", flush=True)

    claim_resp = client.post(f"/api/v1/transport/jobs/{job_id}/accept", headers={"Authorization": f"Bearer {trans_token}"})
    assert claim_resp.status_code == 200
    assert claim_resp.json()["status"] == "accepted"
    assert claim_resp.json()["aggregator_id"] == trans_id

    # Verify Order status transitioned to transport_assigned
    order_assigned_check = client.get(f"/api/v1/orders/{order_id}", headers={"Authorization": f"Bearer {buyer_token}"}).json()
    assert order_assigned_check["status"] == "transport_assigned"
    print("  ✓ Transport Job accepted! Order status synchronized to 'transport_assigned'", flush=True)

    # 8. Test Vehicle & Driver Verification Foundations (Module 8)
    print("\n[8] Testing Vehicle & Driver Registration and Admin Verification...", flush=True)
    # Check registered vehicle from transporter registration
    veh_resp = client.get("/api/v1/fleet/vehicles", headers={"Authorization": f"Bearer {trans_token}"})
    assert veh_resp.status_code == 200
    vehicles = veh_resp.json()
    assert len(vehicles) >= 1
    veh_id = vehicles[0]["id"]
    assert vehicles[0]["vehicle_number"] == "GJ-01-XX-9999"
    assert vehicles[0]["verification_status"] == "pending_verification"
    print(f"  ✓ Vehicle #{veh_id} ('GJ-01-XX-9999') registered with 'pending_verification' status", flush=True)

    # Admin verifies vehicle
    veh_verify = client.patch(
        f"/api/v1/fleet/vehicles/{veh_id}/verify",
        json={"verification_status": "verified", "verification_notes": "RC and fitness certificate verified"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert veh_verify.status_code == 200
    assert veh_verify.json()["verification_status"] == "verified"
    print("  ✓ Admin approved vehicle verification status to 'verified'", flush=True)

    # Register additional vehicle
    new_veh = client.post("/api/v1/fleet/vehicles", json={
        "vehicle_type": "Tractor Trolley",
        "vehicle_number": "GJ-01-TR-4321",
        "capacity_tonnes": 5.0,
        "rc_number": "RC11223344"
    }, headers={"Authorization": f"Bearer {trans_token}"})
    assert new_veh.status_code == 201
    print("  ✓ Second fleet vehicle ('GJ-01-TR-4321') registered by fleet operator", flush=True)

    # Driver profile check
    driver_resp = client.get("/api/v1/fleet/drivers/me", headers={"Authorization": f"Bearer {trans_token}"})
    assert driver_resp.status_code == 200
    driver_id = driver_resp.json()["id"]

    # Admin verifies driver
    driver_verify = client.patch(
        f"/api/v1/fleet/drivers/{driver_id}/verify",
        json={"verification_status": "verified", "verification_notes": "Commercial heavy vehicle driving license verified"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert driver_verify.status_code == 200
    assert driver_verify.json()["verification_status"] == "verified"
    print(f"  ✓ Admin approved driver #{driver_id} license verification to 'verified'", flush=True)

    # 9. Test Controlled Cancellation & Stock Restoration
    print("\n[9] Testing Controlled Cancellation & Stock Restoration...", flush=True)
    # Create second offer on remaining 10 Tonnes
    offer2_resp = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id,
        "quantity": 10.0,
        "offer_price_per_ton": 1500.0,
        "delivery_address": "Test Plant"
    }, headers={"Authorization": f"Bearer {buyer_token}"})
    assert offer2_resp.status_code == 201
    order2_id = offer2_resp.json()["id"]

    # Listing is now completely reserved (0 available)
    l2_check = client.get(f"/api/v1/listings/{listing_id}").json()
    assert l2_check["available_quantity"] == 0.0
    assert l2_check["status"] == "reserved"
    print("  ✓ Stock fully reserved (0.0 T available)", flush=True)

    # Farmer cancels/rejects offer #2
    reject_resp = client.post(
        f"/api/v1/orders/{order2_id}/reject-offer",
        params={"reason": "Cannot supply this week"},
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert reject_resp.status_code == 200
    assert reject_resp.json()["status"] == "offer_rejected"

    # Verify stock restored back to 10.0 Tonnes
    l3_check = client.get(f"/api/v1/listings/{listing_id}").json()
    assert l3_check["available_quantity"] == 10.0
    assert l3_check["status"] == "partially_reserved"
    print("  ✓ Rejection verified: 10.0 Tonnes stock safely restored back to listing!", flush=True)

    print("\n==================================================================", flush=True)
    print(" SUCCESS: ALL 9 MILESTONE 1 VERIFICATION TEST SCENARIOS PASSED!   ", flush=True)
    print("==================================================================", flush=True)


if __name__ == "__main__":
    test_milestone1_full()
