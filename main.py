from fastapi import FastAPI, Request, HTTPException, status, Depends # to create a fastapi app and to handle requests
from fastapi.exceptions import RequestValidationError #handle validation errors
from fastapi.responses import JSONResponse # to handle JSON response
from fastapi.responses import HTMLResponse # to add html response to the endpoint
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates # to use jinja2 to handle html responses
from starlette.exceptions import HTTPException as StarletteHTTPException #FastAPI is based on Starlette for error handling
from schemas import PostCreate, PostResponse, UserCreate, UserResponse
from typing import Annotated 
from sqlalchemy import select
from sqlalchemy.orm import Session
import models
from database import Base, engine, get_db

#Create database tables
Base.metadata.create_all(bind=engine) #look at all of our models that inherit from base and creates the tables if not already present
 
app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static") # to serve static files like css, js, images etc.)
app.mount("/media", StaticFiles(directory="media"), name="media")

templates = Jinja2Templates(directory="templates")


@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request, db: Annotated[Session, Depends(get_db)]):
    result= db.execute(select(models.Post))
    posts = result.scalars().all()
    
    return templates.TemplateResponse(
        request, 
        "home.html", 
        {"posts": posts, "title": "title"})


@app.get("/posts/{post_id}", include_in_schema = False) #fronted for people looking into the site
def post_page(request: Request, post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if post:
        title = post.title[:50]
        return templates.TemplateResponse(
            request,
            "post.html",
            {"post": post, "title": title},
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

@app.get("/api/posts", response_model=list[PostResponse]) # adding response_model -> pydantic will check the post to match our schema and doc will show the same structure. Also filtered out data, not accidentaly exposing data
def get_posts(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post))
    posts = result.scalars().all()
    return posts


@app.get("/api/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if post:
        return post
    # return {"error": {"post not found"}} #because otherwise we would get code 200 which means "OK" but it's not
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

@app.post("/api/users",response_model=UserResponse, status_code=status.HTTP_201_CREATED,)
def create_user(user: UserCreate, db: Annotated[Session, Depends(get_db)]): # this tells FastAPI before creation use get_db and paste the result as the db
    
    result = db.execute(select(models.User).where(models.User.username == user.username)) # gives an object result of the query: the object User o an empty one
    
    existing_user = result.scalars().first() # gives the first User found or None
    
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Username already exists",
                            )

    result = db.execute(select(models.User).where(models.User.email == user.email)) # gives an object result of the query: the object User o an empty one
    
    existing_email = result.scalars().first() # gives the first User found or None
    
    if existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Email already exists",
                            )

    new_user = models.User(username=user.username, email=user.email)
    db.add(new_user)
    db.commit() #execute and save
    db.refresh(new_user) #not strictly necessary but good habit

    return new_user #-> automatically converted to an UserResponse because of response_model=UserResponse

@app.get("/api/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == user_id))

    existing_user = result.scalars().first()

    if existing_user:
        return existing_user
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="User not found",)

@app.get("/api/users/{user_id}/posts", response_model=list[PostResponse])
def get_user_posts(user_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == user_id)) #verify user exist first and then query

    existing_user = result.scalars().first()

    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="User not found",)

    result = db.execute(select(models.Post).where(models.Post.user_id == user_id))
    posts = result.scalars().all()
    return posts


@app.get("/users/{user_id}/posts", include_in_schema=False, name="user_posts")
def user_posts_page(
    request: Request,
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    result = db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    result = db.execute(select(models.Post).where(models.Post.user_id == user_id))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "user_posts.html",
        {"posts": posts, "user": user, "title": f"{user.username}'s Posts"},
    )


@app.post("/api/posts",response_model=PostResponse, status_code=status.HTTP_201_CREATED,)
def create_post(post: PostCreate,db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == post.user_id))
    existing_user = result.scalars().first()
    
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="User not found",)
    new_post = models.Post( #?
        title = post.title,
        content = post.content,
        user_id = post.user_id
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again."
    )

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail": message},
        )

    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": exception.errors()},
        )

    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )

