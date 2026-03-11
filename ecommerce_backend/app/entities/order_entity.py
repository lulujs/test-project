"""SQLAlchemy Order and OrderItem Entities"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.entities.base import Base


class OrderEntity(Base):
    """Order database entity"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    total_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="pending", index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    items = relationship("OrderItemEntity", back_populates="order", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<OrderEntity(id={self.id}, order_number='{self.order_number}', status='{self.status}')>"


class OrderItemEntity(Base):
    """Order item database entity"""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String(200), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)
    
    # Relationship
    order = relationship("OrderEntity", back_populates="items")
    
    def __repr__(self):
        return f"<OrderItemEntity(id={self.id}, product_name='{self.product_name}', quantity={self.quantity})>"
