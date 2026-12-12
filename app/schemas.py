from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, Annotated

class Post(BaseModel):
    title: str
    content: str
    published: bool = True

class UserOut(BaseModel):
    id: int
    email: EmailStr
    username: str
    about: str
    profile_picture: Optional[str] = None
    profile_background: Optional[str] = None
    is_admin: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class UserPublic(BaseModel):
    id: int
    username: str
    about: str
    profile_picture: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfile(UserPublic):
    profile_background: Optional[str] = None


class FollowOut(BaseModel):
    follower_username: str
    followed_username: str
    created_at: datetime

    class Config:
        from_attributes = True

class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    created_at: datetime
    owner_id: int
    owner: UserPublic

    class Config:
        from_attributes = True    


class PostOut(BaseModel):
    Post: PostResponse
    likes: int

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$")
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=30,
        pattern=r"^[A-Za-z0-9_]+$",
    )
    about: Optional[str] = Field(default=None, max_length=280)
    profile_picture: Optional[str] = Field(
        default=None,
        max_length=1_000_000,
        pattern=r"^data:image/jpeg;base64,[A-Za-z0-9+/]+={0,2}$",
    )
    profile_background: Optional[str] = Field(
        default=None,
        max_length=1_000_000,
        pattern=r"^data:image/jpeg;base64,[A-Za-z0-9+/]+={0,2}$",
    )


class UserLogin(BaseModel):
     email: EmailStr
     password: str

class Token(BaseModel):
     access_token: str
     token_type: str

class TokenData(BaseModel):
     id: Optional[int] = None    

class Vote(BaseModel):
     post_id: int
     dir: Annotated[int, Field(ge=0, le=1)]


class ReplyCreate(BaseModel):
    content: str = Field(min_length=1, max_length=500_000)


class ReplyOut(BaseModel):
    id: int
    content: str
    created_at: datetime
    post_id: int
    owner_id: int
    owner: UserPublic

    class Config:
        from_attributes = True
