from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.order import Order, OrderItem, OrderStatus
from app.models.transport import TransportJob
from app.schemas.order import (
    OrderCreateAllocationRequest,
    DirectOfferCreateRequest,
    OrderCancelRequest,
    OrderResponse,
    OrderStatusUpdate,
)
from app.services.allocation import allocate_multi_farmer_order
from app.services.order_lifecycle import (
    create_direct_buyer_offer,
    accept_buyer_offer,
    reject_buyer_offer,
    cancel_order_safely,
    transition_order_status,
)
from app.routers.deps import get_current_user, require_role

router = APIRouter(prefix="/orders", tags=["Orders & Multi-Farmer Allocation"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreateAllocationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.BUYER))
):
    """
    Create Multi-Farmer Order:
    Combines selected farmer contributions into one order, deducting inventory safely.
    """
    contributions_dict = [
        {"listing_id": c.listing_id, "allocated_quantity": c.allocated_quantity}
        for c in payload.contributions
    ]
    order = allocate_multi_farmer_order(
        db=db,
        buyer=current_user,
        requirement_id=payload.requirement_id,
        contributions=contributions_dict,
        delivery_address=payload.delivery_address
    )
    return order


@router.post("/offer", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_direct_offer(
    payload: DirectOfferCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.BUYER))
):
    """
    Direct Purchase Offer ('Express Interest'):
    Buyer submits an offer for a specific farmer listing.
    Atomically reserves the required stock to prevent double-sale.
    """
    return create_direct_buyer_offer(
        db=db,
        buyer=current_user,
        listing_id=payload.listing_id,
        quantity=payload.quantity,
        offer_price_per_ton=payload.offer_price_per_ton,
        delivery_address=payload.delivery_address
    )


@router.post("/{order_id}/accept-offer", response_model=OrderResponse)
def accept_offer(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Farmer accepts the buyer's direct offer.
    Moves status to offer_accepted -> transport_pending and auto-dispatches a transport job.
    """
    return accept_buyer_offer(db=db, order_id=order_id, farmer=current_user)


@router.post("/{order_id}/reject-offer", response_model=OrderResponse)
def reject_offer(
    order_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Farmer rejects buyer offer.
    Restores reserved stock back to the farmer's listing.
    """
    return reject_buyer_offer(db=db, order_id=order_id, farmer=current_user, reason=reason)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    payload: OrderCancelRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Controlled cancellation workflow.
    Validates participant authorization and stage, releases stock, and records reason.
    """
    return cancel_order_safely(db=db, order_id=order_id, actor=current_user, reason=payload.reason)


@router.get("", response_model=List[OrderResponse])
def get_orders(
    status_filter: Optional[OrderStatus] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List orders based on user role:
    - Buyers see their own orders.
    - Farmers see orders where they are the primary farmer or contributed items.
    - Aggregators & Transporters see orders where they are assigned or unassigned transport jobs.
    - Admins see all platform orders.
    """
    query = db.query(Order)
    
    if current_user.role == UserRole.BUYER:
        query = query.filter(Order.buyer_id == current_user.id)
    elif current_user.role == UserRole.FARMER:
        query = query.filter(
            (Order.farmer_id == current_user.id) |
            (Order.id.in_(
                db.query(OrderItem.order_id).filter(OrderItem.farmer_id == current_user.id)
            ))
        )
    elif current_user.role in (UserRole.AGGREGATOR, UserRole.TRANSPORTER):
        query = query.filter(
            Order.id.in_(
                db.query(TransportJob.order_id).filter(
                    (TransportJob.aggregator_id == current_user.id) | (TransportJob.aggregator_id.is_(None))
                )
            )
        )
    
    if status_filter:
        query = query.filter(Order.status == status_filter)

    return query.order_by(desc(Order.created_at)).all()


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get single order details with role-based access verification."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    # Ownership verification
    if current_user.role == UserRole.BUYER and order.buyer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this order")
    elif current_user.role == UserRole.FARMER:
        is_farmer = (order.farmer_id == current_user.id) or any(item.farmer_id == current_user.id for item in order.items)
        if not is_farmer and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this order")
    elif current_user.role in (UserRole.AGGREGATOR, UserRole.TRANSPORTER):
        assigned = any(job.aggregator_id == current_user.id or job.aggregator_id is None for job in order.transport_jobs)
        if not assigned and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this order")
    
    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Advance order through lifecycle statuses with state machine validation:
    - Buyer may cancel unfulfilled orders.
    - Transporter / Admin can advance collection and transit statuses.
    - Admin has full moderation rights.
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if current_user.role == UserRole.BUYER:
        if order.buyer_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this order")
        if payload.status != OrderStatus.CANCELLED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Buyers can only cancel requested or unfulfilled orders")
        return cancel_order_safely(db, order_id, current_user, payload.notes or "Cancelled by buyer")

    elif current_user.role in (UserRole.AGGREGATOR, UserRole.TRANSPORTER):
        assigned = any(job.aggregator_id == current_user.id for job in order.transport_jobs)
        if not assigned and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this order's status")

    elif current_user.role == UserRole.FARMER:
        is_farmer = (order.farmer_id == current_user.id) or any(item.farmer_id == current_user.id for item in order.items)
        if not is_farmer and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this order")

    return transition_order_status(
        db=db,
        order=order,
        target_status=payload.status,
        actor=current_user,
        action="order_status_patch",
        notes=payload.notes
    )
