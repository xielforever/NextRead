from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Integer
import uuid
import datetime
from database import Base

# Adjusted to work seamlessly with SQLite for MVP testing
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)

class Book(Base):
    __tablename__ = "books"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, index=True)
    author = Column(String)
    categories = Column(String) 
    description = Column(String)

class UserBehavior(Base):
    __tablename__ = "user_behaviors"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    book_id = Column(String, ForeignKey("books.id"))
    action_type = Column(String) # view, favor, rate, buy
    action_weight = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)