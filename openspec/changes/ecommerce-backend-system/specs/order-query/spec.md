## ADDED Requirements

### Requirement: Get user orders
The system SHALL provide an API endpoint to retrieve order list for a specific user.

#### Scenario: Successful order list retrieval
- **WHEN** client sends GET request to `/api/users/{user_id}/orders`
- **THEN** system returns HTTP 200 with list of orders in JSON format

#### Scenario: User not found
- **WHEN** client sends GET request to `/api/users/{user_id}/orders` with a non-existent user ID
- **THEN** system returns HTTP 404 with error message "User not found"

#### Scenario: User has no orders
- **WHEN** client sends GET request to `/api/users/{user_id}/orders` for a user with no orders
- **THEN** system returns HTTP 200 with empty array `[]`

### Requirement: Order data structure
The system SHALL return order data with the following fields:

- `id`: Order unique identifier (integer)
- `user_id`: Associated user ID (integer)
- `order_number`: Order reference number (string)
- `total_amount`: Total order amount (number with 2 decimal places)
- `status`: Order status (string: "pending", "paid", "shipped", "delivered", "cancelled")
- `created_at`: Order creation timestamp (ISO 8601 format)
- `updated_at`: Order last update timestamp (ISO 8601 format)
- `items`: List of order items (array)

#### Requirement: Order item structure
Each order item SHALL contain:

- `product_id`: Product identifier (integer)
- `product_name`: Product name (string)
- `quantity`: Quantity ordered (integer)
- `unit_price`: Price per unit (number with 2 decimal places)
- `subtotal`: Line item total (number with 2 decimal places)

### Requirement: Request validation
The system SHALL validate the user ID parameter:

- **WHEN** client sends request with invalid user ID (non-integer)
- **THEN** system returns HTTP 422 with validation error
