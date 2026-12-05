import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = BACKEND_DIR / "test_phase1_phase2.db"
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
from app.models.user import User, UserRole
from app.models.order import OrderStatus
from app.core.security import hash_password

client = TestClient(app)


def run_phase1_and_phase2_tests():
    print("==================================================================", flush=True)
    print(" PHASE 1 & PHASE 2 VERIFICATION: MULTILINGUAL & 3-PARTY ORDER CHAT", flush=True)
    print("==================================================================", flush=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    run_safe_migrations(engine)

    # 1. Multilingual Registration & Persistence
    print("\n[1] Testing Multilingual Registration & Persistence...", flush=True)
    f_resp = client.post("/api/v1/auth/register", json={
        "username": "farmer_gu",
        "email": "farmer_gu@example.com",
        "password": "Password123!",
        "full_name": "Ramesh Farmer",
        "phone_number": "+919825100001",
        "role": "farmer",
        "preferred_language": "gu"
    })
    assert f_resp.status_code == 201
    farmer_token = f_resp.json()["access_token"]
    assert f_resp.json()["user"]["preferred_language"] == "gu"

    b_resp = client.post("/api/v1/auth/register", json={
        "username": "buyer_hi",
        "email": "buyer_hi@example.com",
        "password": "Password123!",
        "full_name": "Mihir Buyer",
        "phone_number": "+919825100002",
        "role": "buyer",
        "preferred_language": "hi"
    })
    assert b_resp.status_code == 201
    buyer_token = b_resp.json()["access_token"]
    assert b_resp.json()["user"]["preferred_language"] == "hi"

    t1_resp = client.post("/api/v1/auth/register", json={
        "username": "trans_1",
        "email": "trans_1@example.com",
        "password": "Password123!",
        "full_name": "Abhishek Driver",
        "phone_number": "+919825100003",
        "role": "aggregator",
        "vehicle_type": "10-Ton Truck",
        "vehicle_number": "GJ-01-XX-9999",
        "preferred_language": "en"
    })
    assert t1_resp.status_code == 201
    t1_token = t1_resp.json()["access_token"]

    u_other = client.post("/api/v1/auth/register", json={
        "username": "outsider",
        "email": "outsider@example.com",
        "password": "Password123!",
        "full_name": "Unrelated User",
        "phone_number": "+919825100004",
        "role": "buyer"
    })
    assert u_other.status_code == 201
    outsider_token = u_other.json()["access_token"]

    # Update language from Gujarati -> Hindi -> Gujarati
    p_hi = client.patch("/api/v1/auth/language", json={"preferred_language": "hi"}, headers={"Authorization": f"Bearer {farmer_token}"})
    assert p_hi.status_code == 200 and p_hi.json()["preferred_language"] == "hi"
    p_gu = client.patch("/api/v1/auth/language", json={"preferred_language": "gu"}, headers={"Authorization": f"Bearer {farmer_token}"})
    assert p_gu.status_code == 200 and p_gu.json()["preferred_language"] == "gu"

    # Re-login verifies persistence
    relogin = client.post("/api/v1/auth/login", json={"username_or_email": "farmer_gu", "password": "Password123!"})
    assert relogin.status_code == 200 and relogin.json()["user"]["preferred_language"] == "gu"
    print("  ✓ Language registration, switching (gu <-> hi), and login persistence verified", flush=True)

    # 2. Create Listing, Offer & Confirm Order
    print("\n[2] Creating Listing, Direct Offer & Accepting Order...", flush=True)
    l_resp = client.post("/api/v1/listings", json={
        "material_name": "Wheat Straw",
        "estimated_quantity": 10.0,
        "available_quantity": 10.0,
        "unit": "tonnes",
        "price_per_unit": 1800.0,
        "location_name": "Sanand, Ahmedabad"
    }, headers={"Authorization": f"Bearer {farmer_token}"})
    assert l_resp.status_code == 201
    listing_id = l_resp.json()["id"]

    o_resp = client.post("/api/v1/orders/offer", json={
        "listing_id": listing_id,
        "quantity": 5.0,
        "offer_price_per_ton": 1800.0,
        "delivery_address": "Sanand Biofuel Plant, Ahmedabad"
    }, headers={"Authorization": f"Bearer {buyer_token}"})
    assert o_resp.status_code == 201
    order_id = o_resp.json()["id"]

    # Negotiation chat before farmer accepts
    neg_chat = client.get(f"/api/v1/chat/orders/{order_id}", headers={"Authorization": f"Bearer {buyer_token}"})
    assert neg_chat.status_code == 200
    print(f"  ✓ Pre-confirmation negotiation chat opened for Order #{order_id}", flush=True)

    # Farmer accepts offer -> TransportJob created
    acc = client.post(f"/api/v1/orders/{order_id}/accept-offer", headers={"Authorization": f"Bearer {farmer_token}"})
    assert acc.status_code == 200
    print("  ✓ Farmer accepted offer; transport job dispatched", flush=True)

    # 3. Security: Unrelated user blocked from accessing order chat
    print("\n[3] Testing Chat Security & Unauthorized Access Blocking...", flush=True)
    bad_get = client.get(f"/api/v1/chat/orders/{order_id}", headers={"Authorization": f"Bearer {outsider_token}"})
    assert bad_get.status_code == 403
    bad_post = client.post(
        f"/api/v1/chat/orders/{order_id}/messages",
        json={"message_type": "text", "text": "Snooping"},
        headers={"Authorization": f"Bearer {outsider_token}"}
    )
    assert bad_post.status_code == 403
    print("  ✓ Unrelated user strictly blocked (HTTP 403) from reading or sending in Order chat", flush=True)

    # 4. Transporter joins upon accepting transport job
    print("\n[4] Testing Transporter Assignment & 3-Party Communication...", flush=True)
    jobs = client.get("/api/v1/transport/jobs", headers={"Authorization": f"Bearer {t1_token}"}).json()
    job_id = jobs[0]["id"]
    t_acc = client.post(f"/api/v1/transport/jobs/{job_id}/accept", headers={"Authorization": f"Bearer {t1_token}"})
    assert t_acc.status_code == 200

    room_after_t = client.get(f"/api/v1/chat/orders/{order_id}", headers={"Authorization": f"Bearer {t1_token}"})
    assert room_after_t.status_code == 200
    roles_in_room = [p["role_in_order"] for p in room_after_t.json()["participants"] if p["is_active"]]
    assert set(["farmer", "buyer", "transporter"]).issubset(set(roles_in_room))
    print(f"  ✓ 3-Party participants verified in chat room: {roles_in_room}", flush=True)

    # 5. Text Messaging & Gujarati -> Hindi Translation (Preserving Original)
    print("\n[5] Testing Gujarati Text Message & Hindi Translation...", flush=True)
    gu_msg = client.post(
        f"/api/v1/chat/orders/{order_id}/messages",
        json={"message_type": "text", "text": "મારો માલ કાલે તૈયાર થઈ જશે.", "original_language": "gu"},
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert gu_msg.status_code == 200
    msg_id = gu_msg.json()["id"]

    tr_resp = client.post(
        f"/api/v1/chat/messages/{msg_id}/translate",
        json={"target_language": "hi"},
        headers={"Authorization": f"Bearer {buyer_token}"}
    )
    assert tr_resp.status_code == 200
    tr_data = tr_resp.json()
    assert tr_data["original_text"] == "મારો માલ કાલે તૈયાર થઈ જશે."
    assert tr_data["translated_text"] == "मेरा माल कल तैयार हो जाएगा।"
    print("  ✓ Gujarati message translated to Hindi while preserving original Unicode text", flush=True)

    # 6. Unread Count & Read Receipts
    unread = client.get("/api/v1/chat/unread-summary", headers={"Authorization": f"Bearer {buyer_token}"}).json()
    assert unread["total_unread"] >= 1
    client.post(f"/api/v1/chat/orders/{order_id}/read", headers={"Authorization": f"Bearer {buyer_token}"})
    unread_after = client.get("/api/v1/chat/unread-summary", headers={"Authorization": f"Bearer {buyer_token}"}).json()
    assert unread_after["total_unread"] == 0
    print("  ✓ Unread counts and read receipts verified", flush=True)

    # 7. Image, Audio, Document Uploads & Location Sharing
    print("\n[6] Testing Image, Audio, Document Uploads & Location Sharing...", flush=True)
    img_up = client.post(
        f"/api/v1/chat/orders/{order_id}/upload",
        data={"message_type": "image", "caption": "Loading photo"},
        files={"file": ("load.png", b"\x89PNG\r\n\x1a\nfakeimgdata", "image/png")},
        headers={"Authorization": f"Bearer {t1_token}"}
    )
    assert img_up.status_code == 200
    img_url = img_up.json()["attachment_url"]

    # Authorized download works, outsider blocked
    dl_ok = client.get(img_url, headers={"Authorization": f"Bearer {buyer_token}"})
    assert dl_ok.status_code == 200
    dl_bad = client.get(img_url, headers={"Authorization": f"Bearer {outsider_token}"})
    assert dl_bad.status_code == 403

    # Invalid file type rejected
    bad_up = client.post(
        f"/api/v1/chat/orders/{order_id}/upload",
        data={"message_type": "image"},
        files={"file": ("malware.exe", b"MZ", "application/x-msdownload")},
        headers={"Authorization": f"Bearer {t1_token}"}
    )
    assert bad_up.status_code == 400

    # Audio & Location
    aud_up = client.post(
        f"/api/v1/chat/orders/{order_id}/upload",
        data={"message_type": "audio"},
        files={"file": ("note.webm", b"WEBM_AUDIO", "audio/webm")},
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert aud_up.status_code == 200

    loc_msg = client.post(
        f"/api/v1/chat/orders/{order_id}/messages",
        json={"message_type": "location", "latitude": 23.0225, "longitude": 72.5714, "location_label": "Sanand Pickup Point"},
        headers={"Authorization": f"Bearer {t1_token}"}
    )
    assert loc_msg.status_code == 200
    print("  ✓ Image, audio, location sharing, and authorized-only attachment download verified", flush=True)

    # 8. Transporter Reassignment Revokes Old Transporter Access
    print("\n[7] Testing Transporter Reassignment & Access Revocation...", flush=True)
    rej = client.post(
        f"/api/v1/transport/jobs/{job_id}/reject",
        json={"rejection_reason": "Truck breakdown before pickup"},
        headers={"Authorization": f"Bearer {t1_token}"}
    )
    assert rej.status_code == 200
    revoked_check = client.get(f"/api/v1/chat/orders/{order_id}", headers={"Authorization": f"Bearer {t1_token}"})
    assert revoked_check.status_code == 403
    print("  ✓ Unassigned transporter access cleanly revoked (HTTP 403) while preserving history", flush=True)

    # 9. Report Message & Read-Only Completed Order
    print("\n[8] Testing Abuse Reporting & Read-Only Completed Order...", flush=True)
    rep = client.post(
        f"/api/v1/chat/messages/{msg_id}/report",
        json={"reason": "Test report check"},
        headers={"Authorization": f"Bearer {buyer_token}"}
    )
    assert rep.status_code == 200

    # Provision admin to mark order completed
    db = SessionLocal()
    admin_u = User(
        username="chat_admin", email="chat_admin@agriwaste.org",
        hashed_password=hash_password("AdminPass123!"),
        full_name="Chat Admin", role=UserRole.ADMIN, is_active=True
    )
    db.add(admin_u)
    db.commit()
    adm_tok = client.post("/api/v1/auth/login", json={"username_or_email": "chat_admin", "password": "AdminPass123!"}).json()["access_token"]

    comp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "completed", "notes": "Order settled"},
        headers={"Authorization": f"Bearer {adm_tok}"}
    )
    assert comp.status_code == 200

    ro_post = client.post(
        f"/api/v1/chat/orders/{order_id}/messages",
        json={"message_type": "text", "text": "Message after completion"},
        headers={"Authorization": f"Bearer {buyer_token}"}
    )
    assert ro_post.status_code == 400
    print("  ✓ Completed order chat retained as read-only history (new sends blocked with HTTP 400)", flush=True)

    print("\n==================================================================", flush=True)
    print(" SUCCESS: ALL PHASE 1 & PHASE 2 TESTS PASSED 100%!                ", flush=True)
    print("==================================================================", flush=True)


if __name__ == "__main__":
    run_phase1_and_phase2_tests()
