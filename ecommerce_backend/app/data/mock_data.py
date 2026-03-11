from datetime import datetime
from decimal import Decimal
from typing import Dict, List
from app.models import User, Order, OrderItem

# Mock user data
MOCK_USERS: Dict[int, User] = {
    1: User(
        id=1,
        username="zhangsan",
        email="zhangsan@example.com",
        full_name="张三",
        phone="13800138000",
        created_at=datetime(2024, 1, 15, 10, 30, 0),
        status="active"
    ),
    2: User(
        id=2,
        username="lisi",
        email="lisi@example.com",
        full_name="李四",
        phone="13800138001",
        created_at=datetime(2024, 2, 20, 14, 45, 0),
        status="active"
    ),
    3: User(
        id=3,
        username="wangwu",
        email="wangwu@example.com",
        full_name="王五",
        phone=None,
        created_at=datetime(2024, 3, 10, 9, 0, 0),
        status="inactive"
    ),
    4: User(
        id=4,
        username="zhaoliu",
        email="zhaoliu@example.com",
        full_name="赵六",
        phone="13800138003",
        created_at=datetime(2024, 4, 5, 16, 20, 0),
        status="active"
    ),
    5: User(
        id=5,
        username="sunqi",
        email="sunqi@example.com",
        full_name="孙七",
        phone="13800138004",
        created_at=datetime(2024, 5, 1, 11, 10, 0),
        status="suspended"
    ),
}

# Mock order data
MOCK_ORDERS: Dict[int, List[Order]] = {
    1: [
        Order(
            id=1,
            user_id=1,
            order_number="ORD20240301001",
            total_amount=Decimal("299.99"),
            status="delivered",
            created_at=datetime(2024, 3, 1, 10, 30, 0),
            updated_at=datetime(2024, 3, 5, 15, 20, 0),
            items=[
                OrderItem(product_id=101, product_name="iPhone 15", quantity=1, unit_price=Decimal("299.99"), subtotal=Decimal("299.99"))
            ]
        ),
        Order(
            id=2,
            user_id=1,
            order_number="ORD20240315002",
            total_amount=Decimal("159.98"),
            status="shipped",
            created_at=datetime(2024, 3, 15, 14, 20, 0),
            updated_at=datetime(2024, 3, 18, 9, 30, 0),
            items=[
                OrderItem(product_id=201, product_name="AirPods Pro", quantity=2, unit_price=Decimal("79.99"), subtotal=Decimal("159.98"))
            ]
        ),
        Order(
            id=3,
            user_id=1,
            order_number="ORD20240410003",
            total_amount=Decimal("89.00"),
            status="paid",
            created_at=datetime(2024, 4, 10, 16, 45, 0),
            updated_at=datetime(2024, 4, 10, 16, 45, 0),
            items=[
                OrderItem(product_id=301, product_name="手机壳", quantity=1, unit_price=Decimal("89.00"), subtotal=Decimal("89.00"))
            ]
        ),
    ],
    2: [
        Order(
            id=4,
            user_id=2,
            order_number="ORD20240320001",
            total_amount=Decimal("4999.00"),
            status="delivered",
            created_at=datetime(2024, 3, 20, 11, 0, 0),
            updated_at=datetime(2024, 3, 25, 14, 30, 0),
            items=[
                OrderItem(product_id=102, product_name="MacBook Pro", quantity=1, unit_price=Decimal("4999.00"), subtotal=Decimal("4999.00"))
            ]
        ),
        Order(
            id=5,
            user_id=2,
            order_number="ORD20240405002",
            total_amount=Decimal("129.90"),
            status="pending",
            created_at=datetime(2024, 4, 5, 9, 15, 0),
            updated_at=datetime(2024, 4, 5, 9, 15, 0),
            items=[
                OrderItem(product_id=302, product_name="键盘", quantity=1, unit_price=Decimal("129.90"), subtotal=Decimal("129.90"))
            ]
        ),
    ],
    3: [
        Order(
            id=6,
            user_id=3,
            order_number="ORD20240325001",
            total_amount=Decimal("199.00"),
            status="cancelled",
            created_at=datetime(2024, 3, 25, 13, 30, 0),
            updated_at=datetime(2024, 3, 26, 10, 0, 0),
            items=[
                OrderItem(product_id=401, product_name="显示器", quantity=1, unit_price=Decimal("199.00"), subtotal=Decimal("199.00"))
            ]
        ),
    ],
    4: [
        Order(
            id=7,
            user_id=4,
            order_number="ORD20240401001",
            total_amount=Decimal("59.99"),
            status="delivered",
            created_at=datetime(2024, 4, 1, 15, 20, 0),
            updated_at=datetime(2024, 4, 4, 11, 0, 0),
            items=[
                OrderItem(product_id=501, product_name="鼠标", quantity=1, unit_price=Decimal("59.99"), subtotal=Decimal("59.99"))
            ]
        ),
        Order(
            id=8,
            user_id=4,
            order_number="ORD20240408002",
            total_amount=Decimal("249.00"),
            status="shipped",
            created_at=datetime(2024, 4, 8, 10, 0, 0),
            updated_at=datetime(2024, 4, 10, 9, 0, 0),
            items=[
                OrderItem(product_id=502, product_name="耳机", quantity=1, unit_price=Decimal("249.00"), subtotal=Decimal("249.00"))
            ]
        ),
        Order(
            id=9,
            user_id=4,
            order_number="ORD20240415003",
            total_amount=Decimal("399.00"),
            status="paid",
            created_at=datetime(2024, 4, 15, 16, 30, 0),
            updated_at=datetime(2024, 4, 15, 16, 30, 0),
            items=[
                OrderItem(product_id=503, product_name="平板", quantity=1, unit_price=Decimal("399.00"), subtotal=Decimal("399.00"))
            ]
        ),
    ],
    5: [
        Order(
            id=10,
            user_id=5,
            order_number="ORD20240420001",
            total_amount=Decimal("999.00"),
            status="pending",
            created_at=datetime(2024, 4, 20, 12, 0, 0),
            updated_at=datetime(2024, 4, 20, 12, 0, 0),
            items=[
                OrderItem(product_id=601, product_name="智能手表", quantity=1, unit_price=Decimal("999.00"), subtotal=Decimal("999.00"))
            ]
        ),
    ],
}


def get_user_by_id(user_id: int) -> User | None:
    """Get user by ID from mock data"""
    return MOCK_USERS.get(user_id)


def get_orders_by_user_id(user_id: int) -> List[Order]:
    """Get orders by user ID from mock data"""
    return MOCK_ORDERS.get(user_id, [])
