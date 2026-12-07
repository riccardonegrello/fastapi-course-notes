from pydantic import BaseModel, ConfigDict, Field 

class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)
    author: str = Field(min_length=1, max_length=50)

class PostCreate(PostBase):
    pass # when we create a post we want that to have title, content and author + useful for later (Authentication)

class PostResponse(PostBase): #what we return from the API
    model_config = ConfigDict(from_attributes=True) #it can read data also from attributes like from database

    id: int
    date_posted: str


