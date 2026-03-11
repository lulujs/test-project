## ADDED Requirements

### Requirement: Database configuration
The system SHALL load database configuration from a YAML file named `database.yaml` located in the application config directory.

The configuration MUST include:
- host: PostgreSQL server hostname
- port: PostgreSQL server port (default 5432)
- database: Database name
- username: Database user
- password: Database password
- pool_size: Maximum number of connections in pool (default 20)
- pool_timeout: Connection timeout in seconds (default 30)

#### Scenario: Load database configuration
- **WHEN** application starts
- **THEN** system reads database.yaml and establishes connection pool

---

### Requirement: Database connection pool
The system SHALL maintain a connection pool using SQLAlchemy.

The pool MUST:
- Have a minimum of 5 idle connections
- Have a maximum of 20 connections
- Recycle connections after 30 minutes
- Timeout after 30 seconds when pool is exhausted

#### Scenario: Acquire connection
- **WHEN** a repository needs to query the database
- **THEN** system acquires a connection from the pool

#### Scenario: Release connection
- **WHEN** repository completes the query
- **THEN** system returns the connection to the pool

#### Scenario: Pool exhaustion
- **WHEN** all connections are in use and a new request arrives
- **THEN** system waits up to pool_timeout seconds, then raises timeout error

---

### Requirement: Database session management
The system SHALL provide a FastAPI dependency for database sessions.

The session MUST:
- Be created for each request (scoped session)
- Be automatically closed after request completion
- Handle transactions automatically (commit on success, rollback on error)

#### Scenario: Request-scoped session
- **WHEN** an HTTP request arrives
- **THEN** a new database session is created and injected into the route handler

#### Scenario: Session cleanup
- **WHEN** HTTP response is sent
- **THEN** the database session is closed and connection returned to pool
