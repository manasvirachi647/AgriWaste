from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.fleet import VerificationStatus


class VehicleCreate(BaseModel):
    vehicle_type: str = Field(..., example="10-Ton Truck")
    vehicle_number: str = Field(..., example="GJ-01-XX-9999")
    capacity_tonnes: float = Field(..., gt=0, example=10.0)
    rc_number: Optional[str] = Field(None, example="RC987654321")
    rc_document_url: Optional[str] = None


class VehicleUpdate(BaseModel):
    vehicle_type: Optional[str] = None
    capacity_tonnes: Optional[float] = None
    rc_number: Optional[str] = None
    rc_document_url: Optional[str] = None
    is_available: Optional[bool] = None


class VehicleResponse(BaseModel):
    id: int
    owner_id: int
    vehicle_type: str
    vehicle_number: str
    capacity_tonnes: float
    rc_number: Optional[str] = None
    rc_document_url: Optional[str] = None
    verification_status: VerificationStatus
    verification_notes: Optional[str] = None
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleVerifyRequest(BaseModel):
    verification_status: VerificationStatus
    verification_notes: Optional[str] = None


class DriverCreate(BaseModel):
    license_number: Optional[str] = Field(None, example="GJ0120200012345")
    license_document_url: Optional[str] = None
    fleet_owner_id: Optional[int] = None


class DriverResponse(BaseModel):
    id: int
    user_id: int
    fleet_owner_id: Optional[int] = None
    license_number: Optional[str] = None
    license_document_url: Optional[str] = None
    verification_status: VerificationStatus
    verification_notes: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DriverVerifyRequest(BaseModel):
    verification_status: VerificationStatus
    verification_notes: Optional[str] = None
