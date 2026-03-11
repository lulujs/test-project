"""Order Repository"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError

from app.entities.order_entity import OrderEntity, OrderItemEntity
from app.models.order import Order, OrderItem, OrderCreate


class OrderRepository:
    """Order data repository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, order_id: int) -> Optional[Order]:
        """Get order by ID with items"""
        entity = (
            self.db.query(OrderEntity)
            .options(joinedload(OrderEntity.items))
            .filter(OrderEntity.id == order_id)
            .first()
        )
        if entity:
            return self._to_model(entity)
        return None
    
    def get_by_order_number(self, order_number: str) -> Optional[Order]:
        """Get order by order number with items"""
        entity = (
            self.db.query(OrderEntity)
            .options(joinedload(OrderEntity.items))
            .filter(OrderEntity.order_number == order_number)
            .first()
        )
        if entity:
            return self._to_model(entity)
        return None
    
    def get_by_user_id(self, user_id: int, limit: int = 100, offset: int = 0) -> List[Order]:
        """Get orders by user ID (without items for performance)"""
        entities = (
            self.db.query(OrderEntity)
            .filter(OrderEntity.user_id == user_id)
            .order_by(OrderEntity.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_model(e) for e in entities]
    
    def get_by_user_id_with_items(self, user_id: int, limit: int = 100, offset: int = 0) -> List[Order]:
        """Get orders by user ID with items"""
        entities = (
            self.db.query(OrderEntity)
            .options(joinedload(OrderEntity.items))
            .filter(OrderEntity.user_id == user_id)
            .order_by(OrderEntity.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_model(e) for e in entities]
    
    def create(self, order_data: OrderCreate) -> Order:
        """Create a new order with items"""
        # Generate order number
        order_number = self._generate_order_number()
        
        # Calculate total amount
        total_amount = sum(item.subtotal for item in order_data.items)
        
        # Create order entity
        order_entity = OrderEntity(
            user_id=order_data.user_id,
            order_number=order_number,
            total_amount=total_amount,
            status=order_data.status or "pending"
        )
        
        # Create order items
        items_entities = []
        for item in order_data.items:
            item_entity = OrderItemEntity(
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal
            )
            items_entities.append(item_entity)
        
        order_entity.items = items_entities
        
        try:
            self.db.add(order_entity)
            self.db.commit()
            self.db.refresh(order_entity)
            # Reload with items
            return self.get_by_id(order_entity.id)
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Failed to create order")
    
    def update_status(self, order_id: int, status: str) -> Optional[Order]:
        """Update order status"""
        entity = self.db.query(OrderEntity).filter(OrderEntity.id == order_id).first()
        if not entity:
            return None
        
        entity.status = status
        entity.updated_at = datetime.utcnow()
        
        try:
            self.db.commit()
            self.db.refresh(entity)
            return self.get_by_id(order_id)
        except Exception:
            self.db.rollback()
            raise ValueError("Failed to update order status")
    
    def delete(self, order_id: int) -> bool:
        """Delete an order"""
        entity = self.db.query(OrderEntity).filter(OrderEntity.id == order_id).first()
        if not entity:
            return False
        
        try:
            self.db.delete(entity)
            self.db.commit()
            return True
        except Exception:
            self.db.rollback()
            return False
    
    def _generate_order_number(self) -> str:
        """Generate a unique order number"""
        from datetime import datetime
        import random
        import string
        
        date_str = datetime.utcnow().strftime("%Y%m%d")
        random_str = ''.join(random.choices(string.digits, k=5))
        return f"ORD-{date_str}-{random_str}"
    
    def _to_model(self, entity: OrderEntity) -> Order:
        """Convert entity to Pydantic model"""
        items = [
            OrderItem(
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal
            )
            for item in entity.items
        ]
        
        return Order(
            id=entity.id,
            user_id=entity.user_id,
            order_number=entity.order_number,
            total_amount=entity.total_amount,
            status=entity.status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            items=items
        )
