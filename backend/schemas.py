from pydantic import BaseModel
from typing import Optional

class BehaviorCreate(BaseModel):
    book_id: str
    action_type: str
    action_weight: float

class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    categories: Optional[str] = None
    
    class Config:
        from_attributes = True