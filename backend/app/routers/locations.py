from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import BuyerProfile
from app.data.gujarat_locations import GUJARAT_LOCATIONS, INDUSTRY_TYPES

router = APIRouter(prefix="/locations", tags=["Gujarat Locations & Industries"])


@router.get("/districts")
def get_gujarat_districts():
    return {
        "state": "Gujarat",
        "districts": sorted(GUJARAT_LOCATIONS.keys()),
    }


@router.get("/talukas")
def get_talukas_by_district(district: str = Query(..., min_length=1)):
    d = GUJARAT_LOCATIONS.get(district)
    if not d:
        return {"district": district, "talukas": []}
    return {
        "district": district,
        "talukas": [
            {"name": name, "pincode": info["pincode"]}
            for name, info in d["talukas"].items()
        ],
    }


@router.get("/villages")
def search_villages(
    district: str = Query(..., min_length=1),
    taluka: str = Query(..., min_length=1),
    q: Optional[str] = Query(None),
):
    d = GUJARAT_LOCATIONS.get(district)
    if not d:
        return {"district": district, "taluka": taluka, "villages": [], "pincode": None}
    t_info = d["talukas"].get(taluka)
    if not t_info:
        return {"district": district, "taluka": taluka, "villages": [], "pincode": d.get("defaultPin")}
    villages: List[str] = list(t_info["villages"])
    if q and q.strip():
        ql = q.strip().lower()
        villages = [v for v in villages if ql in v.lower()]
    return {
        "district": district,
        "taluka": taluka,
        "pincode": t_info["pincode"],
        "villages": villages,
    }


@router.get("/industries")
def search_industries(
    district: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Returns configured Gujarat industry suggestions + previously registered custom factories from DB.
    """
    results = []
    seen = set()

    districts_to_scan = [district] if (district and district in GUJARAT_LOCATIONS) else list(GUJARAT_LOCATIONS.keys())
    for dist_name in districts_to_scan:
        for ind in GUJARAT_LOCATIONS[dist_name].get("industries", []):
            key = ind["name"].strip().lower()
            if key not in seen:
                seen.add(key)
                results.append({**ind, "district": dist_name, "source": "directory"})

    # Include custom registered buyer companies from DB
    db_buyers = db.query(BuyerProfile).filter(BuyerProfile.company_name.isnot(None)).all()
    for b in db_buyers:
        if not b.company_name:
            continue
        if district and b.district and b.district.lower() != district.lower():
            continue
        key = b.company_name.strip().lower()
        if key not in seen:
            seen.add(key)
            results.append({
                "name": b.company_name.strip(),
                "type": b.industry_type or "Other",
                "pincode": b.pincode or "",
                "taluka": b.taluka or "",
                "district": b.district or "",
                "source": "registered",
            })

    if q and q.strip():
        ql = q.strip().lower()
        results = [r for r in results if ql in r["name"].lower() or ql in (r.get("type") or "").lower()]

    return {
        "industry_types": INDUSTRY_TYPES,
        "industries": results[:50],
    }
