from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.fleet import Vehicle, Driver, VerificationStatus
from app.schemas.fleet import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse,
    VehicleVerifyRequest,
    DriverCreate,
    DriverResponse,
    DriverVerifyRequest,
)
from app.routers.deps import get_current_user, require_role

router = APIRouter(prefix="/fleet", tags=["Fleet & Driver Verification Management"])


@router.post("/vehicles", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def register_vehicle(
    payload: VehicleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fleet Owner / Transporter registers a vehicle.
    Initial state is 'pending_verification' until admin verifies RC and fitness documents.
    """
    if current_user.role not in (UserRole.AGGREGATOR, UserRole.TRANSPORTER, UserRole.ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only fleet owners and transporters can register vehicles")

    existing = db.query(Vehicle).filter(Vehicle.vehicle_number == payload.vehicle_number).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Vehicle number {payload.vehicle_number} is already registered")

    vehicle = Vehicle(
        owner_id=current_user.id,
        vehicle_type=payload.vehicle_type,
        vehicle_number=payload.vehicle_number,
        capacity_tonnes=payload.capacity_tonnes,
        rc_number=payload.rc_number,
        rc_document_url=payload.rc_document_url,
        verification_status=VerificationStatus.PENDING_VERIFICATION,
        is_available=True
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("/vehicles", response_model=List[VehicleResponse])
def list_vehicles(
    verification_status: Optional[VerificationStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List vehicles:
    - Fleet Owners / Transporters see their own vehicles.
    - Admin sees all platform vehicles.
    """
    query = db.query(Vehicle)
    if current_user.role != UserRole.ADMIN:
        query = query.filter(Vehicle.owner_id == current_user.id)

    if verification_status:
        query = query.filter(Vehicle.verification_status == verification_status)

    return query.order_by(desc(Vehicle.created_at)).all()


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get vehicle details with ownership check."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")

    if current_user.role != UserRole.ADMIN and vehicle.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this vehicle")

    return vehicle


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    payload: VehicleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update vehicle specifications or availability."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")

    if current_user.role != UserRole.ADMIN and vehicle.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to edit this vehicle")

    if payload.vehicle_type is not None:
        vehicle.vehicle_type = payload.vehicle_type
    if payload.capacity_tonnes is not None:
        vehicle.capacity_tonnes = payload.capacity_tonnes
    if payload.rc_number is not None:
        vehicle.rc_number = payload.rc_number
    if payload.rc_document_url is not None:
        vehicle.rc_document_url = payload.rc_document_url
    if payload.is_available is not None:
        vehicle.is_available = payload.is_available

    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.patch("/vehicles/{vehicle_id}/verify", response_model=VehicleResponse)
def verify_vehicle_admin(
    vehicle_id: int,
    payload: VehicleVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Admin verifies or rejects a vehicle registration."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")

    vehicle.verification_status = payload.verification_status
    vehicle.verification_notes = payload.verification_notes
    vehicle.verified_by = current_user.id
    vehicle.verified_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.post("/drivers", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
def register_driver(
    payload: DriverCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Register a driver profile with DL number.
    Initial state is 'pending_verification'.
    """
    if current_user.role not in (UserRole.TRANSPORTER, UserRole.AGGREGATOR, UserRole.ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only transporters can register as drivers")

    existing = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Driver profile already exists for this account")

    driver = Driver(
        user_id=current_user.id,
        fleet_owner_id=payload.fleet_owner_id,
        license_number=payload.license_number,
        license_document_url=payload.license_document_url,
        verification_status=VerificationStatus.PENDING_VERIFICATION,
        is_active=True
    )
    db.add(driver)
    db.commit()
    db.refresh(driver)
    return driver


@router.get("/drivers/me", response_model=DriverResponse)
def get_my_driver_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's driver profile and verification status."""
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found")
    return driver


@router.patch("/drivers/{driver_id}/verify", response_model=DriverResponse)
def verify_driver_admin(
    driver_id: int,
    payload: DriverVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Admin verifies or rejects a driver license document."""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found")

    driver.verification_status = payload.verification_status
    driver.verification_notes = payload.verification_notes
    driver.verified_by = current_user.id
    driver.verified_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(driver)
    return driver
