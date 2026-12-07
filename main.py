from fastapi import FastAPI, Request, HTTPException, status # to create a fastapi app and to handle requests
from fastapi.exceptions import RequestValidationError #handle validation errors
from fastapi.responses import JSONResponse # to handle JSON response
from fastapi.responses import HTMLResponse # to add html response to the endpoint
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates # to use jinja2 to handle html responses
from starlette.exceptions import HTTPException as StarletteHTTPException #FastAPI is based on Starlette for error handling
from schemas import PostCreate, PostResponse

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static") # to serve static files like css, js, images etc.)

templates = Jinja2Templates(directory="templates")

## dummy data for testing

posts: list[dict] = [
    {
        "id": 1,
        "author": "Corey Schafer",
        "title": "FastAPI is Awesome",
        "content": "This framework is really easy to use and super fast.",
        "date_posted": "April 20, 2025",
    },
    {
        "id": 2,
        "author": "Jane Doe",
        "title": "Python is Great for Web Development",
        "content": "Python is a great language for web development, and FastAPI makes it even better.",
        "date_posted": "April 21, 2025",
    },
]

@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request):
    return templates.TemplateResponse(
        request, 
        "home.html", 
        {"posts": posts, "title": "title"})


@app.get("/api/posts", response_model=list[PostResponse]) # adding response_model -> pydantic will check the post to match our schema and doc will show the same structure. Also filtered out data, not accidentaly exposing data
def get_posts():
    return posts

@app.get("/posts/{post_id}", include_in_schema = False) #fronted for people looking into the site
def post_page(request: Request, post_id: int):
    for post in posts:
        if post.get("id")== post_id:
            title = post['title'][:50]
            return templates.TemplateResponse(request, 
                                              "post.html", 
                                              {"post": post, "title": title})
    # return {"error": {"post not found"}} #because otherwise we would get code 200 which means "OK" but it's not
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                        detail="Post not found")

@app.get("/api/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: int):
    for post in posts:
        if post.get("id")== post_id:
            return post
    # return {"error": {"post not found"}} #because otherwise we would get code 200 which means "OK" but it's not
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

@app.post(
    "/api/posts",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: PostCreate):
    new_id = max(p["id"] for p in posts) + 1 if posts else 1 #temporary dummy data
    new_post = {
        "id": new_id,
        "author": post.author,
        "title": post.title,
        "content": post.content,
        "date_posted": "April 23, 2025",
    }
    posts.append(new_post)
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

