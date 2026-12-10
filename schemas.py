from pydantic import BaseModel, ConfigDict, Field, EmailStr
from datetime import datetime


class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(min_length=1, max_length=100)

class UserCreate(UserBase):
    # we will define a psswrd in the future
    pass

class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True) #pydantic can reads its property

    id: int
    image_file: str | None
    image_path: str #-> its a property of the class User (see models.py)

class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)
    # author: str = Field(min_length=1, max_length=50) -> not a str anymore, now the author is identified by the author or user id!

class PostCreate(PostBase):
    user_id: int #TEMPORARY
    pass # when we create a post we want that to have title, content and author + useful for later (Authentication)

class PostResponse(PostBase): #what we return from the API
    model_config = ConfigDict(from_attributes=True) #it can read data also from attributes like from database

    id: int
    user_id: int
    date_posted: datetime
    author: UserResponse


# Per esempio con un comando tipo GET /api/posts/1
# {
#   "title": "FastAPI is Awesome",
#   "content": "This framework is really easy...",
#   "id": 1,
#   "user_id": 3,
#   "date_posted": "2026-12-09T16:30:00Z",
#   "author": {
#     "username": "corey",
#     "email": "corey@example.com",
#     "id": 3,
#     "image_file": null,
#     "image_path": "/static/profile_pics/default.jpg"
#   }
# }