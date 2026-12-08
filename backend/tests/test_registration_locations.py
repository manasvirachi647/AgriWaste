import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = BACKEND_DIR / "test_reg_locations.db"
if TEST_DB.exists():
    try:
        TEST_DB.unlink()
    except Exception:
        pass

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine
from app.migrations import run_safe_migrations

client = TestClient(app)


def run_registration_tests():
    print("==================================================================", flush=True)
    print(" REGISTRATION TEST: FARMER LOCATION & INDUSTRY CUSTOMIZATION      ", flush=True)
    print("==================================================================", flush=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    run_safe_migrations(engine)

    # 1. Location & Industry lookup endpoints
    d_res = client.get("/api/v1/locations/districts")
    assert d_res.status_code == 200 and "Ahmedabad" in d_res.json()["districts"]

    t_res = client.get("/api/v1/locations/talukas?district=Ahmedabad")
    assert t_res.status_code == 200 and any(t["name"] == "Sanand" for t in t_res.json()["talukas"])

    v_res = client.get("/api/v1/locations/villages?district=Ahmedabad&taluka=Sanand&q=Bol")
    assert v_res.status_code == 200 and v_res.json()["villages"] == ["Bol"]

    i_res = client.get("/api/v1/locations/industries?district=Ahmedabad&q=Arvind")
    assert i_res.status_code == 200 and len(i_res.json()["industries"]) >= 1
    assert "Agro Processing" in i_res.json()["industry_types"]
    print("  ✓ District, Taluka, Village search & Industry lookup APIs verified")

    # 2. Farmer registration with cascading location + PIN + complete address
    f1 = client.post("/api/v1/auth/register", json={
        "username": "farmer_loc1",
        "email": "farmer_loc1@example.com",
        "password": "Password123!",
        "full_name": "Haribhai Patel",
        "phone_number": "9825100101",
        "role": "farmer",
        "state": "Gujarat",
        "district": "Ahmedabad",
        "taluka": "Sanand",
        "farm_village": "Bol",
        "pincode": "382110",
        "complete_address": "Survey 42, Near Canal Road, Bol",
    })
    assert f1.status_code == 201, f1.text
    fp1 = f1.json()["user"]["farmer_profile"]
    assert fp1["district"] == "Ahmedabad"
    assert fp1["taluka"] == "Sanand"
    assert fp1["farm_village"] == "Bol"
    assert fp1["pincode"] == "382110"
    assert fp1["complete_address"] == "Survey 42, Near Canal Road, Bol"

    # 3. Farmer registration with manual/unlisted village
    f2 = client.post("/api/v1/auth/register", json={
        "username": "farmer_manual",
        "email": "farmer_manual@example.com",
        "password": "Password123!",
        "full_name": "Kantibhai Gohil",
        "phone_number": "9825100102",
        "role": "farmer",
        "state": "Gujarat",
        "district": "Surat",
        "taluka": "Kamrej",
        "farm_village": "My Custom Wadi Village",
        "pincode": "394185",
        "complete_address": "Plot 9, Kamrej Road",
    })
    assert f2.status_code == 201, f2.text
    assert f2.json()["user"]["farmer_profile"]["farm_village"] == "My Custom Wadi Village"

    # Invalid PIN must fail
    bad_pin = client.post("/api/v1/auth/register", json={
        "username": "bad_pin_user",
        "email": "badpin@example.com",
        "password": "Password123!",
        "full_name": "Bad Pin",
        "phone_number": "9825100103",
        "role": "farmer",
        "pincode": "01234",
    })
    assert bad_pin.status_code == 400
    print("  ✓ Farmer cascading location, manual village, and PIN validation verified")

    # 4. Buyer registration with completely new custom factory & custom industry type
    b1 = client.post("/api/v1/auth/register", json={
        "username": "buyer_custom",
        "email": "buyer_custom@example.com",
        "password": "Password123!",
        "full_name": "Nikhil Shah",
        "phone_number": "9825100104",
        "role": "buyer",
        "state": "Gujarat",
        "district": "Rajkot",
        "taluka": "Gondal",
        "company_name": "Saurashtra Custom BioPellets Pvt Ltd",
        "industry_type": "Custom Pyrolysis Biochar",
        "facility_address": "Plot 108, Gondal GIDC Phase 2",
        "pincode": "360311",
    })
    assert b1.status_code == 201, b1.text
    bp1 = b1.json()["user"]["buyer_profile"]
    assert bp1["company_name"] == "Saurashtra Custom BioPellets Pvt Ltd"
    assert bp1["industry_type"] == "Custom Pyrolysis Biochar"
    assert bp1["district"] == "Rajkot"
    assert bp1["taluka"] == "Gondal"
    assert bp1["pincode"] == "360311"
    assert bp1["facility_address"] == "Plot 108, Gondal GIDC Phase 2"

    # Custom factory should now appear in searchable /locations/industries
    search_custom = client.get("/api/v1/locations/industries?district=Rajkot&q=Saurashtra Custom")
    assert search_custom.status_code == 200
    assert any(i["name"] == "Saurashtra Custom BioPellets Pvt Ltd" for i in search_custom.json()["industries"])

    # Login continues to work and returns saved profile
    login_res = client.post("/api/v1/auth/login", json={"username_or_email": "buyer_custom", "password": "Password123!"})
    assert login_res.status_code == 200
    assert login_res.json()["user"]["buyer_profile"]["company_name"] == "Saurashtra Custom BioPellets Pvt Ltd"
    print("  ✓ Custom industry/factory registration, DB searchability, and login verified")

    print("\n==================================================================", flush=True)
    print(" SUCCESS: ALL REGISTRATION LOCATION & INDUSTRY TESTS PASSED!     ", flush=True)
    print("==================================================================", flush=True)


if __name__ == "__main__":
    run_registration_tests()
