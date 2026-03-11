from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories import UserRepository, OrderRepository
from app.models import User, Order

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get user by ID
    """
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/{user_id}/orders", response_model=List[Order])
async def get_user_orders(user_id: int, db: Session = Depends(get_db)):
    """
    Get orders for a specific user
    """
    # Check if user exists first
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get orders
    order_repo = OrderRepository(db)
    orders = order_repo.get_by_user_id_with_items(user_id)
    return orders
