## ADDED Requirements

### Requirement: Mock user data
The system SHALL provide mock user data for testing and development.

#### Scenario: User data exists
- **WHEN** system queries user by ID
- **THEN** system returns mock user data from memory storage

#### Requirement: Minimum mock data
The system SHALL include at least 5 mock users with diverse data:

- Different account statuses (active, inactive, suspended)
- Users with and without phone numbers
- Users created at different timestamps

### Requirement: Mock order data
The system SHALL provide mock order data for testing and development.

#### Scenario: Order data exists
- **WHEN** system queries orders by user ID
- **THEN** system returns mock order data from memory storage

#### Requirement: Minimum mock data
The system SHALL include at least 10 mock orders:

- Different order statuses (pending, paid, shipped, delivered, cancelled)
- Multiple orders per user (at least 2 users with 3+ orders)
- Orders with different item counts (1-5 items per order)

### Requirement: Data consistency
The system SHALL maintain referential integrity between mock data:

- **WHEN** querying orders for a user
- **THEN** all returned orders SHALL have matching user_id
- **WHEN** querying a user with orders
- **THEN** the user exists in the mock user data
