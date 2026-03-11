from fastapi import APIRouter, HTTPException
from typing import List
from app.data import get_user_by_id, get_orders_by_user_id
from app.models import User, Order

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int):
    """
    Get user by ID
    """
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/{user_id}/orders", response_model=List[Order])
async def get_user_orders(user_id: int):
    """
    Get orders for a specific user
    """
    # Check if user exists first
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get orders
    orders = get_orders_by_user_id(user_id)
    return orders
