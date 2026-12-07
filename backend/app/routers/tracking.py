import math
from datetime import datetime, timezone
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.database import get_db
from app.models.order import Order, OrderStatus
from app.models.transport import TransportJob, TransportLocationPoint, TransportStatus
from app.models.user import AggregatorProfile, User, UserRole
from app.routers.deps import get_current_user, require_role
from app.schemas.transport import (
    LocationPointResponse,
    TrackingLocationUpdate,
    TrackingStartRequest,
    TrackingStateResponse,
)

router = APIRouter(prefix="/transport", tags=["Live Transporter Tracking"])

# In-memory WebSocket connection registry per order_id
_tracking_ws_rooms: Dict[int, List[WebSocket]] = {}


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


async def _broadcast_location(order_id: int, payload: dict) -> None:
    conns = _tracking_ws_rooms.get(order_id, [])
    dead = []
    for ws in list(conns):
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        if ws in conns:
            conns.remove(ws)


def _ensure_transporter_owns_job(job: TransportJob, user: User) -> None:
    if user.role not in (UserRole.AGGREGATOR, UserRole.TRANSPORTER, UserRole.ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only assigned transporters can control trip tracking")
    if user.role != UserRole.ADMIN and job.aggregator_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this transport job")


def _can_view_order_tracking(order: Order, job: Optional[TransportJob], user: User) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    if user.id == order.buyer_id or user.id == order.farmer_id:
        return True
    if any(item.farmer_id == user.id for item in (order.items or [])):
        return True
    if job and job.aggregator_id == user.id:
        return True
    return False


def _build_tracking_state(db: Session, order: Order, job: Optional[TransportJob]) -> TrackingStateResponse:
    now = datetime.now(timezone.utc)
    is_stale = False
    stale_message = None

    if job and job.tracking_active and not job.tracking_paused:
        if job.last_location_at is None:
            is_stale = True
            stale_message = "Waiting for initial GPS coordinates from transporter."
        else:
            last_dt = job.last_location_at
            if last_dt.tzinfo is None:
                last_dt = last_dt.replace(tzinfo=timezone.utc)
            age_sec = (now - last_dt).total_seconds()
            if age_sec > 120:
                is_stale = True
                stale_message = "Live tracking is temporarily unavailable (last GPS update is older than 2 minutes)."

    remaining_km = None
    eta_minutes = None
    if job and job.current_lat is not None and job.current_lng is not None and job.delivery_lat is not None and job.delivery_lng is not None:
        remaining_km = _haversine_km(job.current_lat, job.current_lng, job.delivery_lat, job.delivery_lng)
        eta_minutes = max(1, int(round((remaining_km / 40.0) * 60)))

    recent_points: List[LocationPointResponse] = []
    if job:
        pts = (
            db.query(TransportLocationPoint)
            .filter(TransportLocationPoint.job_id == job.id)
            .order_by(desc(TransportLocationPoint.recorded_at))
            .limit(30)
            .all()
        )
        recent_points = [LocationPointResponse.model_validate(p) for p in reversed(pts)]

    driver_name = job.driver_name if job else None
    vehicle_number = job.vehicle_number if job else None
    if job and job.aggregator_id and (not driver_name or not vehicle_number):
        agg = db.query(User).filter(User.id == job.aggregator_id).first()
        prof = db.query(AggregatorProfile).filter(AggregatorProfile.user_id == job.aggregator_id).first()
        driver_name = driver_name or (agg.full_name if agg else None)
        vehicle_number = vehicle_number or (prof.vehicle_number if prof else None)

    return TrackingStateResponse(
        order_id=order.id,
        job_id=job.id if job else None,
        trip_status=job.status.value if job else order.status.value,
        tracking_active=bool(job and job.tracking_active),
        tracking_paused=bool(job and job.tracking_paused),
        is_stale=is_stale,
        stale_message=stale_message,
        current_lat=job.current_lat if job else None,
        current_lng=job.current_lng if job else None,
        last_location_at=job.last_location_at if job else None,
        pickup_location=(job.pickup_location if job else order.pickup_location),
        delivery_location=(job.delivery_location if job else order.delivery_location),
        pickup_lat=job.pickup_lat if job else None,
        pickup_lng=job.pickup_lng if job else None,
        delivery_lat=job.delivery_lat if job else None,
        delivery_lng=job.delivery_lng if job else None,
        driver_name=driver_name,
        vehicle_number=vehicle_number,
        remaining_distance_km=remaining_km,
        eta_minutes=eta_minutes,
        google_maps_api_key=settings.GOOGLE_MAPS_API_KEY or "",
        recent_points=recent_points,
    )


@router.post("/jobs/{job_id}/tracking/start", response_model=TrackingStateResponse)
def start_trip_tracking(
    job_id: int,
    payload: TrackingStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.AGGREGATOR)),
):
    if not payload.location_permission_granted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Location permission is required before starting live trip tracking.",
        )

    job = db.query(TransportJob).filter(TransportJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transport job not found")
    _ensure_transporter_owns_job(job, current_user)

    if job.status in (TransportStatus.DELIVERED, TransportStatus.COMPLETED, TransportStatus.CANCELLED, TransportStatus.REJECTED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Cannot start tracking when job is '{job.status.value}'")

    now = datetime.now(timezone.utc)
    job.tracking_active = True
    job.tracking_paused = False
    if job.trip_started_at is None:
        job.trip_started_at = now

    prof = db.query(AggregatorProfile).filter(AggregatorProfile.user_id == current_user.id).first()
    job.driver_name = job.driver_name or current_user.full_name
    job.vehicle_number = job.vehicle_number or (prof.vehicle_number if prof else None)

    if payload.pickup_lat is not None and payload.pickup_lng is not None:
        job.pickup_lat = payload.pickup_lat
        job.pickup_lng = payload.pickup_lng
    if payload.delivery_lat is not None and payload.delivery_lng is not None:
        job.delivery_lat = payload.delivery_lat
        job.delivery_lng = payload.delivery_lng

    if payload.lat is not None and payload.lng is not None:
        job.current_lat = payload.lat
        job.current_lng = payload.lng
        job.last_location_at = now
        db.add(TransportLocationPoint(
            job_id=job.id,
            order_id=job.order_id,
            transporter_id=current_user.id,
            lat=payload.lat,
            lng=payload.lng,
            accuracy_m=payload.accuracy_m,
            recorded_at=now,
        ))

    if job.status == TransportStatus.ASSIGNED:
        job.status = TransportStatus.ACCEPTED

    db.commit()
    db.refresh(job)
    order = db.query(Order).filter(Order.id == job.order_id).first()
    return _build_tracking_state(db, order, job)


@router.post("/jobs/{job_id}/tracking/pause", response_model=TrackingStateResponse)
def pause_trip_tracking(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.AGGREGATOR)),
):
    job = db.query(TransportJob).filter(TransportJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transport job not found")
    _ensure_transporter_owns_job(job, current_user)
    if not job.tracking_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tracking is not active for this job")

    job.tracking_paused = True
    db.commit()
    db.refresh(job)
    order = db.query(Order).filter(Order.id == job.order_id).first()
    return _build_tracking_state(db, order, job)


@router.post("/jobs/{job_id}/tracking/resume", response_model=TrackingStateResponse)
def resume_trip_tracking(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.AGGREGATOR)),
):
    job = db.query(TransportJob).filter(TransportJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transport job not found")
    _ensure_transporter_owns_job(job, current_user)
    if job.status in (TransportStatus.DELIVERED, TransportStatus.COMPLETED, TransportStatus.CANCELLED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot resume tracking on a finished trip")

    job.tracking_active = True
    job.tracking_paused = False
    db.commit()
    db.refresh(job)
    order = db.query(Order).filter(Order.id == job.order_id).first()
    return _build_tracking_state(db, order, job)


@router.post("/jobs/{job_id}/tracking/location", response_model=TrackingStateResponse)
async def push_transporter_gps_location(
    job_id: int,
    payload: TrackingLocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.AGGREGATOR)),
):
    job = db.query(TransportJob).filter(TransportJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transport job not found")
    _ensure_transporter_owns_job(job, current_user)

    if job.status in (TransportStatus.DELIVERED, TransportStatus.COMPLETED, TransportStatus.CANCELLED, TransportStatus.REJECTED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Trip is already completed/cancelled; tracking has stopped")
    if not job.tracking_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tracking has not been started for this trip")
    if job.tracking_paused:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tracking is currently paused")

    now = datetime.now(timezone.utc)
    job.current_lat = payload.lat
    job.current_lng = payload.lng
    job.last_location_at = now
    if payload.pickup_lat is not None and payload.pickup_lng is not None and job.pickup_lat is None:
        job.pickup_lat = payload.pickup_lat
        job.pickup_lng = payload.pickup_lng
    if payload.delivery_lat is not None and payload.delivery_lng is not None and job.delivery_lat is None:
        job.delivery_lat = payload.delivery_lat
        job.delivery_lng = payload.delivery_lng

    pt = TransportLocationPoint(
        job_id=job.id,
        order_id=job.order_id,
        transporter_id=current_user.id,
        lat=payload.lat,
        lng=payload.lng,
        accuracy_m=payload.accuracy_m,
        speed_mps=payload.speed_mps,
        heading=payload.heading,
        recorded_at=now,
    )
    db.add(pt)
    db.commit()
    db.refresh(job)

    order = db.query(Order).filter(Order.id == job.order_id).first()
    state = _build_tracking_state(db, order, job)
    await _broadcast_location(job.order_id, state.model_dump(mode="json"))
    return state


@router.get("/orders/{order_id}/tracking", response_model=TrackingStateResponse)
def get_order_live_tracking(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    job = (
        db.query(TransportJob)
        .filter(TransportJob.order_id == order_id)
        .order_by(desc(TransportJob.assigned_at))
        .first()
    )
    if not _can_view_order_tracking(order, job, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view tracking for this order")

    return _build_tracking_state(db, order, job)


@router.websocket("/ws/{order_id}")
async def tracking_websocket(
    websocket: WebSocket,
    order_id: int,
    token: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    if not token:
        await websocket.close(code=4401)
        return
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        await websocket.close(code=4401)
        return

    user = db.query(User).filter(User.id == user_id).first()
    order = db.query(Order).filter(Order.id == order_id).first()
    job = db.query(TransportJob).filter(TransportJob.order_id == order_id).order_by(desc(TransportJob.assigned_at)).first()
    if not user or not order or not _can_view_order_tracking(order, job, user):
        await websocket.close(code=4403)
        return

    await websocket.accept()
    room = _tracking_ws_rooms.setdefault(order_id, [])
    room.append(websocket)
    try:
        await websocket.send_json(_build_tracking_state(db, order, job).model_dump(mode="json"))
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        if websocket in room:
            room.remove(websocket)
