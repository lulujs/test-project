"""User Repository"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import bcrypt

from app.entities.user_entity import UserEntity
from app.models.user import User, UserCreate, UserUpdate


class UserRepository:
    """User data repository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        entity = self.db.query(UserEntity).filter(UserEntity.id == user_id).first()
        if entity:
            return self._to_model(entity)
        return None
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        entity = self.db.query(UserEntity).filter(UserEntity.username == username).first()
        if entity:
            return self._to_model(entity)
        return None
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        entity = self.db.query(UserEntity).filter(UserEntity.email == email).first()
        if entity:
            return self._to_model(entity)
        return None
    
    def create(self, user_data: UserCreate) -> Optional[User]:
        """Create a new user"""
        # Hash password
        password_hash = bcrypt.hashpw(
            user_data.password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        entity = UserEntity(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            phone=user_data.phone,
            password_hash=password_hash,
            status=user_data.status or "active"
        )
        
        try:
            self.db.add(entity)
            self.db.commit()
            self.db.refresh(entity)
            return self._to_model(entity)
        except IntegrityError:
            self.db.rollback()
            raise ValueError(f"User with username '{user_data.username}' or email '{user_data.email}' already exists")
    
    def update(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """Update an existing user"""
        entity = self.db.query(UserEntity).filter(UserEntity.id == user_id).first()
        if not entity:
            return None
        
        # Update only non-None fields
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(entity, key, value)
        
        entity.updated_at = datetime.utcnow()
        
        try:
            self.db.commit()
            self.db.refresh(entity)
            return self._to_model(entity)
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Username or email already exists")
    
    def list_by_status(self, status: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[User]:
        """List users by status with pagination"""
        query = self.db.query(UserEntity)
        if status:
            query = query.filter(UserEntity.status == status)
        
        entities = query.offset(offset).limit(limit).all()
        return [self._to_model(e) for e in entities]
    
    def _to_model(self, entity: UserEntity) -> User:
        """Convert entity to Pydantic model"""
        return User(
            id=entity.id,
            username=entity.username,
            email=entity.email,
            full_name=entity.full_name,
            phone=entity.phone,
            created_at=entity.created_at,
            status=entity.status
        )
