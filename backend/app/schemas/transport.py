from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from app.models.transport import TransportStatus


class TransportJobResponse(BaseModel):
    id: int
    order_id: int
    order_item_id: Optional[int] = None
    aggregator_id: Optional[int] = None
    
    farmer_id: Optional[int] = None
    farmer_name: Optional[str] = None
    farmer_phone: Optional[str] = None
    
    buyer_id: Optional[int] = None
    buyer_name: Optional[str] = None
    buyer_phone: Optional[str] = None
    
    waste_type: Optional[str] = None
    expected_quantity: Optional[float] = None
    actual_quantity: Optional[float] = None
    discrepancy_flag: Optional[bool] = False
    discrepancy_reason: Optional[str] = None
    
    pickup_location: Optional[str] = None
    delivery_location: Optional[str] = None
    scheduled_pickup_date: Optional[str] = None
    rejection_reason: Optional[str] = None

    pickup_locations_json: Optional[str] = "[]"
    dropoff_location: Optional[str] = None
    estimated_distance_km: Optional[float] = None
    estimated_cost: Optional[float] = None
    actual_cost: Optional[float] = None
    
    status: TransportStatus
    notes: Optional[str] = None
    assigned_at: datetime
    picked_up_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    tracking_active: bool = False
    tracking_paused: bool = False
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    last_location_at: Optional[datetime] = None
    driver_name: Optional[str] = None
    vehicle_number: Optional[str] = None

    class Config:
        from_attributes = True


class TrackingStartRequest(BaseModel):
    location_permission_granted: bool = Field(..., description="Must be true after transporter grants GPS permission")
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    accuracy_m: Optional[float] = None
    pickup_lat: Optional[float] = Field(None, ge=-90, le=90)
    pickup_lng: Optional[float] = Field(None, ge=-180, le=180)
    delivery_lat: Optional[float] = Field(None, ge=-90, le=90)
    delivery_lng: Optional[float] = Field(None, ge=-180, le=180)


class TrackingLocationUpdate(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    accuracy_m: Optional[float] = None
    speed_mps: Optional[float] = None
    heading: Optional[float] = None
    pickup_lat: Optional[float] = Field(None, ge=-90, le=90)
    pickup_lng: Optional[float] = Field(None, ge=-180, le=180)
    delivery_lat: Optional[float] = Field(None, ge=-90, le=90)
    delivery_lng: Optional[float] = Field(None, ge=-180, le=180)


class LocationPointResponse(BaseModel):
    lat: float
    lng: float
    accuracy_m: Optional[float] = None
    recorded_at: datetime

    class Config:
        from_attributes = True


class TrackingStateResponse(BaseModel):
    order_id: int
    job_id: Optional[int] = None
    trip_status: str
    tracking_active: bool
    tracking_paused: bool
    is_stale: bool
    stale_message: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    last_location_at: Optional[datetime] = None
    pickup_location: Optional[str] = None
    delivery_location: Optional[str] = None
    pickup_lat: Optional[float] = None
    pickup_lng: Optional[float] = None
    delivery_lat: Optional[float] = None
    delivery_lng: Optional[float] = None
    driver_name: Optional[str] = None
    vehicle_number: Optional[str] = None
    remaining_distance_km: Optional[float] = None
    eta_minutes: Optional[int] = None
    google_maps_api_key: str = ""
    recent_points: List[LocationPointResponse] = []


class TransportStatusUpdate(BaseModel):
    status: TransportStatus
    notes: Optional[str] = None


class TransportRejectRequest(BaseModel):
    rejection_reason: str = Field(..., min_length=3, description="Mandatory reason for declining the transport job")


class TransportPickupRequest(BaseModel):
    actual_quantity: float = Field(..., gt=0, description="Actual agricultural waste collected in tonnes")
    notes: Optional[str] = None


class TransportDeliverRequest(BaseModel):
    notes: Optional[str] = None


class AggregatorStatsResponse(BaseModel):
    total_assigned: int
    pending_pickups: int
    pending_deliveries: int
    completed_trips: int


class AggregatorProfileResponse(BaseModel):
    id: int
    username: str
    full_name: str
    email: str
    phone_number: Optional[str] = None
    operating_district: Optional[str] = None
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
    capacity_tonnes: Optional[float] = None
    profile_id: Optional[str] = "AGY-TRN-3001"


class AggregatorProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    operating_district: Optional[str] = None
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
