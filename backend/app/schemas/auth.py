from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole
from app.schemas.user import UserResponse


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    password: str = Field(..., min_length=6, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=100)
    phone_number: Optional[str] = None
    role: UserRole = UserRole.FARMER
    preferred_language: Optional[str] = "en"

    # Optional role profile setup fields on registration
    farm_village: Optional[str] = None
    taluka: Optional[str] = None
    district: Optional[str] = None
    complete_address: Optional[str] = None
    company_name: Optional[str] = None
    industry_type: Optional[str] = None
    facility_address: Optional[str] = None
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    profile_id: Optional[str] = None


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class LanguageUpdateRequest(BaseModel):
    preferred_language: str = Field(..., example="gu")
