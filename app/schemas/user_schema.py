from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from enum import IntEnum

class RegistrationRole(IntEnum):
    seller = 2
    customer = 3

class UserBase(BaseModel):
    username: str = Field(
        ..., 
        min_length=3, 
        max_length=50, 
        pattern=r"^[a-zA-Z0-9_]+$", 
        description="Username can only contain letters, numbers, and underscores."
    )
    email: EmailStr
    phone: Optional[str] = Field(
        None, 
        min_length=10, 
        max_length=15, 
        pattern=r"^\+?[1-9]\d{1,14}$",
        description="Valid international phone number (e.g. +919876543210)"
    )

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters long")
    role_id: RegistrationRole = Field(default=RegistrationRole.customer, description="2 for Seller, 3 for Customer")

class UserResponse(UserBase):
    id: int
    uuid: str
    is_verified: bool

    class Config:
        from_attributes = True

# 1) SELF-REFERENCE EXAMPLE (For future Review/Comment system)
class Comment(BaseModel):
    id: int
    text: str
    # Self-referencing class for nested replies
    replies: Optional[List['Comment']] = [] 

# Pydantic v2 me self-reference ko resolve karne ke liye:
Comment.model_rebuild()