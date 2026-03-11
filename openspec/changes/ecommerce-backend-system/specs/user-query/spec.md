## ADDED Requirements

### Requirement: Get user by ID
The system SHALL provide an API endpoint to retrieve user information by user ID.

#### Scenario: Successful user retrieval
- **WHEN** client sends GET request to `/api/users/{user_id}` with a valid user ID
- **THEN** system returns HTTP 200 with user data in JSON format

#### Scenario: User not found
- **WHEN** client sends GET request to `/api/users/{user_id}` with a non-existent user ID
- **THEN** system returns HTTP 404 with error message "User not found"

### Requirement: User data structure
The system SHALL return user data with the following fields:

- `id`: User unique identifier (integer)
- `username`: User login name (string)
- `email`: User email address (string)
- `full_name`: User full name (string)
- `phone`: User phone number (string, nullable)
- `created_at`: Account creation timestamp (ISO 8601 format)
- `status`: Account status (string: "active", "inactive", "suspended")

### Requirement: Request validation
The system SHALL validate the user ID parameter:

- **WHEN** client sends request with invalid user ID (non-integer)
- **THEN** system returns HTTP 422 with validation error
