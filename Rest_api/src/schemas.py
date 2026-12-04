from datetime import datetime
from typing import List, Optional, Literal, Any
from pydantic import BaseModel, Field, EmailStr


class UserModel(BaseModel):
    username: str = Field(min_length=5, max_length=16)
    email: EmailStr
    password: str = Field(min_length=6, max_length=10)



class UserDb(BaseModel):
    id:int
    username: str
    avatar: str

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    user: UserDb
    detail: str = "User successfully created"

class UserLogin(BaseModel):
    email: EmailStr = Field(min_length=5, max_length=40)
    password:str  = Field(min_length=6, max_length=10)

class UserShow(BaseModel):
    username:str
    register_at:datetime


class TokenModel(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RequestEmail(BaseModel):
    email: EmailStr

class RequestPermission(UserModel):
    pass

class PictureModel(BaseModel):
    url: str
    tags: list[int] = Field(default_factory=list)
    description: str | None = None

class PictureAdd(BaseModel):
    tags: list[str] = Field(default_factory=list, max_length=5)
    description: str | None = None

class PictureUpdate(BaseModel):
    description: str | None = None

class PictureUrl(BaseModel):
    url: str


class TransformCreate(BaseModel):
    width: int = Field(default=500, ge=1, le=2000)
    height: int = Field(default=500, ge=1, le=2000)
    crop: Literal["fill", "fit", "scale", "thumb"] = "fill"
    quality: Literal["auto", "best", "good", "eco"] = "auto"
    effect: Literal["grayscale", "sepia"] | None = None

class TransformResponse(BaseModel):
    id:int
    url:str
    original_id:int
    user_id:int
    transformations: dict[str, Any]

class CommentCreate(BaseModel):
    content: str
    picture_id: int

class CommentUpdate(BaseModel):
    id: int
    content: str


class CommentResponse(BaseModel):
    id: int
    content: str
    picture_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True