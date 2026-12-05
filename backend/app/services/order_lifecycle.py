from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User, UserRole
from app.models.listing import WasteListing, ListingStatus
from app.models.order import Order, OrderItem, OrderStatus, OrderStatusHistory
from app.models.transport import TransportJob, TransportStatus


VALID_TRANSITIONS = {
    OrderStatus.OFFER_SENT: [
        OrderStatus.OFFER_ACCEPTED,
        OrderStatus.OFFER_REJECTED,
        OrderStatus.OFFER_EXPIRED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.OFFER_ACCEPTED: [
        OrderStatus.TRANSPORT_PENDING,
        OrderStatus.TRANSPORT_ASSIGNED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.REQUESTED: [
        OrderStatus.ACCEPTED,
        OrderStatus.TRANSPORT_PENDING,
        OrderStatus.COLLECTION_SCHEDULED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.ACCEPTED: [
        OrderStatus.TRANSPORT_PENDING,
        OrderStatus.COLLECTION_SCHEDULED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.TRANSPORT_PENDING: [
        OrderStatus.TRANSPORT_ASSIGNED,
        OrderStatus.PICKUP_IN_PROGRESS,
        OrderStatus.COLLECTION_SCHEDULED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.TRANSPORT_ASSIGNED: [
        OrderStatus.PICKUP_IN_PROGRESS,
        OrderStatus.PICKUP_VERIFIED,
        OrderStatus.COLLECTED,
        OrderStatus.TRANSPORT_PENDING,  # When transporter declines or job is reassigned
        OrderStatus.CANCELLED
    ],
    OrderStatus.COLLECTION_SCHEDULED: [
        OrderStatus.PICKUP_IN_PROGRESS,
        OrderStatus.COLLECTED,
        OrderStatus.PICKUP_VERIFIED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.PICKUP_IN_PROGRESS: [
        OrderStatus.PICKUP_VERIFIED,
        OrderStatus.COLLECTED,
        OrderStatus.DISPUTED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.PICKUP_VERIFIED: [
        OrderStatus.IN_TRANSIT,
        OrderStatus.DISPUTED
    ],
    OrderStatus.COLLECTED: [
        OrderStatus.IN_TRANSIT,
        OrderStatus.DELIVERED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.IN_TRANSIT: [
        OrderStatus.ARRIVED_AT_DESTINATION,
        OrderStatus.DELIVERY_VERIFIED,
        OrderStatus.DELIVERED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.ARRIVED_AT_DESTINATION: [
        OrderStatus.DELIVERY_VERIFIED,
        OrderStatus.DELIVERED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.DELIVERY_VERIFIED: [
        OrderStatus.PAYMENT_PROCESSING,
        OrderStatus.COMPLETED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.DELIVERED: [
        OrderStatus.PAYMENT_PROCESSING,
        OrderStatus.COMPLETED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.PAYMENT_PROCESSING: [
        OrderStatus.COMPLETED,
        OrderStatus.DISPUTED
    ],
    OrderStatus.DISPUTED: [
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
        OrderStatus.ON_HOLD
    ],
    OrderStatus.ON_HOLD: [
        OrderStatus.TRANSPORT_PENDING,
        OrderStatus.IN_TRANSIT,
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED
    ],
    OrderStatus.COMPLETED: [],
    OrderStatus.CANCELLED: [],
    OrderStatus.OFFER_REJECTED: [],
    OrderStatus.OFFER_EXPIRED: []
}


def record_status_history(
    db: Session,
    order_id: int,
    from_status: Optional[str],
    to_status: str,
    actor_id: int,
    actor_role: str,
    action: str,
    notes: Optional[str] = None
) -> OrderStatusHistory:
    """Creates an audit log entry for the order status transition."""
    history = OrderStatusHistory(
        order_id=order_id,
        from_status=str(from_status) if from_status else None,
        to_status=str(to_status),
        actor_id=actor_id,
        actor_role=actor_role,
        action=action,
        notes=notes,
        created_at=datetime.now(timezone.utc)
    )
    db.add(history)
    return history


def release_order_inventory(db: Session, order: Order):
    """
    Restores reserved stock back to listings when an order or offer is cancelled/rejected.
    Prevents permanent stock leakage and ensures data consistency.
    """
    if order.items and len(order.items) > 0:
        for item in order.items:
            listing = db.query(WasteListing).filter(WasteListing.id == item.listing_id).first()
            if listing:
                listing.available_quantity = round(listing.available_quantity + item.committed_quantity, 2)
                if listing.available_quantity >= listing.estimated_quantity:
                    listing.available_quantity = listing.estimated_quantity
                    listing.status = ListingStatus.AVAILABLE
                else:
                    listing.status = ListingStatus.PARTIALLY_RESERVED
    elif order.listing_id:
        listing = db.query(WasteListing).filter(WasteListing.id == order.listing_id).first()
        if listing:
            listing.available_quantity = round(listing.available_quantity + order.total_quantity, 2)
            if listing.available_quantity >= listing.estimated_quantity:
                listing.available_quantity = listing.estimated_quantity
                listing.status = ListingStatus.AVAILABLE
            else:
                listing.status = ListingStatus.PARTIALLY_RESERVED


def transition_order_status(
    db: Session,
    order: Order,
    target_status: OrderStatus,
    actor: User,
    action: str,
    notes: Optional[str] = None
) -> Order:
    """
    Central state machine enforcement. Validates transition rules and logs audit history.
    """
    current_status = order.status
    if current_status == target_status:
        return order  # Idempotent no-op

    # Admin bypass allowed for emergency dispute interventions
    if actor.role != UserRole.ADMIN:
        allowed = VALID_TRANSITIONS.get(current_status, [])
        if target_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid state transition: Cannot move order from '{current_status.value}' to '{target_status.value}'"
            )

    order.status = target_status
    record_status_history(
        db=db,
        order_id=order.id,
        from_status=current_status.value,
        to_status=target_status.value,
        actor_id=actor.id,
        actor_role=actor.role.value,
        action=action,
        notes=notes
    )

    # Roll back inventory if cancelled or rejected
    if target_status in (OrderStatus.CANCELLED, OrderStatus.OFFER_REJECTED):
        release_order_inventory(db, order)

    db.commit()
    db.refresh(order)
    if target_status in (OrderStatus.COMPLETED, OrderStatus.CANCELLED):
        from app.services.chat_service import ensure_order_chat_room
        ensure_order_chat_room(db, order)
    return order


def create_direct_buyer_offer(
    db: Session,
    buyer: User,
    listing_id: int,
    quantity: float,
    offer_price_per_ton: float,
    delivery_address: str
) -> Order:
    """
    Buyer makes a direct offer on a farmer's crop residue listing.
    Atomically locks/reserves the listing quantity to prevent duplicate sale.
    """
    listing = db.query(WasteListing).filter(WasteListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Residue listing not found")

    if listing.status not in (ListingStatus.AVAILABLE, ListingStatus.PARTIALLY_RESERVED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Listing is not available for offers (current status: {listing.status.value})"
        )

    if quantity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be greater than zero")

    if listing.available_quantity < quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Requested quantity ({quantity} {listing.unit}) exceeds available stock ({listing.available_quantity} {listing.unit})"
        )

    # Atomic stock reservation
    listing.available_quantity = round(listing.available_quantity - quantity, 2)
    if listing.available_quantity <= 0.0:
        listing.available_quantity = 0.0
        listing.status = ListingStatus.RESERVED
    else:
        listing.status = ListingStatus.PARTIALLY_RESERVED

    total_amount = round(quantity * offer_price_per_ton, 2)

    order = Order(
        buyer_id=buyer.id,
        farmer_id=listing.farmer_id,
        listing_id=listing.id,
        total_quantity=quantity,
        unit=listing.unit,
        total_amount=total_amount,
        offer_price_per_ton=offer_price_per_ton,
        delivery_address=delivery_address,
        status=OrderStatus.OFFER_SENT
    )
    db.add(order)
    db.flush()

    # Create associated OrderItem
    item = OrderItem(
        order_id=order.id,
        listing_id=listing.id,
        farmer_id=listing.farmer_id,
        committed_quantity=quantity,
        price_per_unit=offer_price_per_ton,
        subtotal=total_amount,
        farmer_status="pending"
    )
    db.add(item)

    record_status_history(
        db=db,
        order_id=order.id,
        from_status=None,
        to_status=OrderStatus.OFFER_SENT.value,
        actor_id=buyer.id,
        actor_role=buyer.role.value,
        action="offer_created",
        notes=f"Offer submitted: {quantity} {listing.unit} at Rs.{offer_price_per_ton}/ton"
    )

    db.commit()
    db.refresh(order)
    from app.services.chat_service import ensure_order_chat_room
    ensure_order_chat_room(db, order)
    return order


def accept_buyer_offer(
    db: Session,
    order_id: int,
    farmer: User
) -> Order:
    """
    Farmer accepts buyer's offer. Transitions to offer_accepted -> transport_pending
    and automatically dispatches transport haulage assignment for transporters.
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.farmer_id != farmer.id and farmer.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the listing farmer can accept this offer")

    if order.status != OrderStatus.OFFER_SENT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot accept offer in '{order.status.value}' status"
        )

    # Transition to OFFER_ACCEPTED then TRANSPORT_PENDING
    transition_order_status(
        db=db,
        order=order,
        target_status=OrderStatus.OFFER_ACCEPTED,
        actor=farmer,
        action="farmer_accepted_offer",
        notes="Farmer approved price and pickup terms"
    )

    order.status = OrderStatus.TRANSPORT_PENDING
    record_status_history(
        db=db,
        order_id=order.id,
        from_status=OrderStatus.OFFER_ACCEPTED.value,
        to_status=OrderStatus.TRANSPORT_PENDING.value,
        actor_id=farmer.id,
        actor_role=farmer.role.value,
        action="transport_dispatch_requested",
        notes="Transport dispatch initiated for regional fleet"
    )

    # Automatically generate TransportJob if one doesn't exist
    existing_job = db.query(TransportJob).filter(TransportJob.order_id == order.id).first()
    if not existing_job:
        farmer_profile = farmer.farmer_profile
        buyer_user = db.query(User).filter(User.id == order.buyer_id).first()
        buyer_profile = buyer_user.buyer_profile if buyer_user else None

        pickup_loc = farmer_profile.farm_village if farmer_profile and farmer_profile.farm_village else "Farm Location"
        if farmer_profile and farmer_profile.district:
            pickup_loc += f", {farmer_profile.district}"

        drop_loc = order.delivery_address or (buyer_profile.facility_address if buyer_profile else "Industrial Facility")

        listing_material = "Crop Residue"
        if order.listing:
            listing_material = order.listing.material_name

        job = TransportJob(
            order_id=order.id,
            aggregator_id=None,  # Available for open claiming/assignment
            farmer_id=farmer.id,
            farmer_name=farmer.full_name,
            farmer_phone=farmer.phone_number,
            buyer_id=order.buyer_id,
            buyer_name=buyer_user.full_name if buyer_user else "Buyer",
            buyer_phone=buyer_user.phone_number if buyer_user else None,
            waste_type=listing_material,
            expected_quantity=order.total_quantity,
            pickup_location=pickup_loc,
            delivery_location=drop_loc,
            status=TransportStatus.ASSIGNED,
            estimated_distance_km=25.0,
            estimated_cost=round(order.total_quantity * 250.0, 2),
            notes=f"Auto-dispatched for Order #{order.id}"
        )
        db.add(job)

    db.commit()
    db.refresh(order)
    from app.services.chat_service import ensure_order_chat_room
    ensure_order_chat_room(db, order)
    return order


def reject_buyer_offer(
    db: Session,
    order_id: int,
    farmer: User,
    reason: Optional[str] = None
) -> Order:
    """
    Farmer rejects buyer's offer. Transitions to offer_rejected and restores stock.
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.farmer_id != farmer.id and farmer.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the listing farmer can reject this offer")

    if order.status != OrderStatus.OFFER_SENT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reject offer in '{order.status.value}' status"
        )

    transition_order_status(
        db=db,
        order=order,
        target_status=OrderStatus.OFFER_REJECTED,
        actor=farmer,
        action="farmer_rejected_offer",
        notes=reason or "Farmer declined offer terms"
    )
    return order


def cancel_order_safely(
    db: Session,
    order_id: int,
    actor: User,
    reason: str
) -> Order:
    """
    Controlled cancellation workflow. Validates actor authorization, verifies permitted stages,
    restores reserved listing inventory, and cancels any pending transport jobs.
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    # Only participants or admin can cancel
    is_participant = (order.buyer_id == actor.id) or (order.farmer_id == actor.id) or (actor.role == UserRole.ADMIN)
    if not is_participant:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to cancel this order")

    # Cannot cancel once trip has completed or delivered without admin dispute process
    if order.status in (OrderStatus.DELIVERED, OrderStatus.DELIVERY_VERIFIED, OrderStatus.COMPLETED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel delivered/completed order. Please file a dispute ticket instead."
        )

    order.cancellation_reason = reason
    order.cancellation_actor_id = actor.id
    order.cancelled_at = datetime.now(timezone.utc)

    # Cancel associated transport jobs
    for job in order.transport_jobs:
        if job.status not in (TransportStatus.DELIVERED, TransportStatus.COMPLETED):
            job.status = TransportStatus.CANCELLED
            job.rejection_reason = f"Order cancelled: {reason}"

    transition_order_status(
        db=db,
        order=order,
        target_status=OrderStatus.CANCELLED,
        actor=actor,
        action="order_cancelled",
        notes=reason
    )
    return order
