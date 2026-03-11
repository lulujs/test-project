## ADDED Requirements

### Requirement: Users table schema
The system SHALL provide a users table in PostgreSQL with the following schema:

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PRIMARY KEY | Auto-increment user ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | User login name |
| email | VARCHAR(100) | UNIQUE, NOT NULL | User email address |
| full_name | VARCHAR(100) | NOT NULL | User full name |
| phone | VARCHAR(20) | NULLABLE | User phone number |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| status | VARCHAR(20) | DEFAULT 'active' | User account status |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation time |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record update time |

The users table MUST have indexes on:
- username (for login lookups)
- email (for account recovery)
- status (for account filtering)

#### Scenario: Create new user
- **WHEN** a new user registers with valid username, email, and password
- **THEN** system inserts a new record into users table with generated id and timestamps

#### Scenario: Update user profile
- **WHEN** user updates their full_name or phone
- **THEN** system updates the record and sets updated_at to current time

#### Scenario: Deactivate user account
- **WHEN** admin sets user status to 'inactive'
- **THEN** the user's status is updated and login is prevented

---

### Requirement: Orders table schema
The system SHALL provide an orders table in PostgreSQL with the following schema:

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PRIMARY KEY | Auto-increment order ID |
| user_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to users.id |
| order_number | VARCHAR(50) | UNIQUE, NOT NULL | Human-readable order number |
| total_amount | DECIMAL(10,2) | NOT NULL | Order total amount |
| status | VARCHAR(20) | DEFAULT 'pending' | Order status |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Order creation time |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Order update time |

The orders table MUST have indexes on:
- user_id (for user's order history)
- order_number (for order lookup)
- status (for order filtering)
- created_at (for time-based queries)

#### Scenario: Create new order
- **WHEN** a new order is placed with items and total amount
- **THEN** system inserts a new record into orders table with generated id

#### Scenario: Update order status
- **WHEN** order status changes (e.g., pending → paid)
- **THEN** the order's status and updated_at are updated

---

### Requirement: Order items table schema
The system SHALL provide an order_items table in PostgreSQL with the following schema:

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PRIMARY KEY | Auto-increment item ID |
| order_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to orders.id |
| product_id | INTEGER | NOT NULL | Product identifier |
| product_name | VARCHAR(200) | NOT NULL | Product name at time of order |
| quantity | INTEGER | NOT NULL, > 0 | Number of items |
| unit_price | DECIMAL(10,2) | NOT NULL | Price per unit |
| subtotal | DECIMAL(10,2) | NOT NULL | quantity × unit_price |

The order_items table MUST have an index on:
- order_id (for fetching order items)

#### Scenario: Add items to order
- **WHEN** order is created with multiple products
- **THEN** system inserts corresponding records into order_items table

#### Scenario: Delete order cascade
- **WHEN** an order is deleted
- **THEN** all associated order_items are automatically deleted (CASCADE)
