## ADDED Requirements

### Requirement: Get order by ID
The system SHALL provide a method to retrieve an order by its ID from the database.

The method MUST:
- Accept order_id as integer parameter
- Return an Order Pydantic model with items if found
- Return None if order does not exist

#### Scenario: Order exists
- **WHEN** querying for an existing order ID
- **THEN** system returns Order model with all fields and items populated

#### Scenario: Order not found
- **WHEN** querying for a non-existent order ID
- **THEN** system returns None

---

### Requirement: Get order by order number
The system SHALL provide a method to retrieve an order by its order number.

The method MUST:
- Accept order_number as string parameter
- Return an Order Pydantic model with items if found
- Return None if order does not exist

#### Scenario: Order number exists
- **WHEN** querying for an existing order number
- **THEN** system returns Order model with all fields and items

---

### Requirement: Get orders by user ID
The system SHALL provide a method to retrieve all orders for a specific user.

The method MUST:
- Accept user_id as integer parameter
- Return a list of Order models (without items for performance)
- Order by created_at descending (newest first)
- Support pagination with limit and offset

#### Scenario: User has orders
- **WHEN** querying orders for a user with existing orders
- **THEN** system returns list of orders sorted by created_at descending

#### Scenario: User has no orders
- **WHEN** querying orders for a user with no orders
- **THEN** system returns empty list

#### Scenario: Paginated orders
- **WHEN** querying orders with limit=10 and offset=0
- **THEN** system returns first 10 orders

---

### Requirement: Get order with items
The system SHALL provide a method to retrieve an order along with all its items.

The method MUST:
- Accept order_id as parameter
- Use eager loading to fetch items in a single query
- Return Order model with items list populated

#### Scenario: Order with multiple items
- **WHEN** querying an order that has multiple items
- **THEN** system returns order with all items in the items list

---

### Requirement: Create new order
The system SHALL provide a method to create a new order with items in the database.

The method MUST:
- Accept order data including user_id, items list
- Generate unique order_number (e.g., ORD-YYYYMMDD-XXXXX)
- Calculate total_amount from items
- Insert order and all items in a transaction
- Return created Order model with items

#### Scenario: Create order with items
- **WHEN** creating an order with multiple items
- **THEN** system creates order record and multiple order_items records in a transaction

#### Scenario: Create order fails
- **WHEN** creating an order fails (e.g., invalid user_id)
- **THEN** system rolls back the transaction and raises error

---

### Requirement: Update order status
The system SHALL provide a method to update an order's status.

The method MUST:
- Accept order_id and new status
- Set updated_at to current timestamp
- Return updated Order model
- Return None if order does not exist
- Only allow valid status values: pending, paid, shipped, delivered, cancelled

#### Scenario: Update order status
- **WHEN** updating order status from 'pending' to 'paid'
- **THEN** system returns Order model with status='paid'

---

### Requirement: Delete order
The system SHALL provide a method to delete an order.

The method MUST:
- Accept order_id as parameter
- Delete order and all associated items (CASCADE)
- Return True if deleted, False if not found

#### Scenario: Delete order
- **WHEN** deleting an existing order
- **THEN** system deletes order and all items, returns True
