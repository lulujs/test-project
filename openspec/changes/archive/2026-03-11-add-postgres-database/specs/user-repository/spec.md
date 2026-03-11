## ADDED Requirements

### Requirement: Get user by ID
The system SHALL provide a method to retrieve a user by their ID from the database.

The method MUST:
- Accept user_id as integer parameter
- Return a User Pydantic model if found
- Return None if user does not exist
- Use parameterized queries to prevent SQL injection

#### Scenario: User exists
- **WHEN** querying for an existing user ID
- **THEN** system returns User model with all fields populated

#### Scenario: User not found
- **WHEN** querying for a non-existent user ID
- **THEN** system returns None

---

### Requirement: Get user by username
The system SHALL provide a method to retrieve a user by their username from the database.

The method MUST:
- Accept username as string parameter
- Return a User Pydantic model if found
- Return None if user does not exist

#### Scenario: Username exists
- **WHEN** querying for an existing username
- **THEN** system returns User model with all fields populated

#### Scenario: Username not found
- **WHEN** querying for a non-existent username
- **THEN** system returns None

---

### Requirement: Create new user
The system SHALL provide a method to create a new user in the database.

The method MUST:
- Accept user data as UserCreate Pydantic model
- Hash the password using bcrypt before storing
- Return the created User model with generated ID
- Raise IntegrityError if username or email already exists

#### Scenario: Create user with unique credentials
- **WHEN** creating a user with unique username and email
- **THEN** system returns User model with generated id and timestamps

#### Scenario: Create user with duplicate username
- **WHEN** creating a user with existing username
- **THEN** system raises IntegrityError

---

### Requirement: Update user
The system SHALL provide a method to update an existing user in the database.

The method MUST:
- Accept user_id and update data
- Only update non-None fields
- Set updated_at to current timestamp
- Return updated User model
- Return None if user does not exist

#### Scenario: Update user profile
- **WHEN** updating user's full_name and phone
- **THEN** system returns User model with updated fields

#### Scenario: Update non-existent user
- **WHEN** updating a user that doesn't exist
- **THEN** system returns None

---

### Requirement: List users by status
The system SHALL provide a method to list users filtered by status.

The method MUST:
- Accept optional status parameter
- Return a list of User models
- Support pagination with limit and offset

#### Scenario: List active users
- **WHEN** querying for users with status='active'
- **THEN** system returns list of active users
