from fastapi import FastAPI, Request, HTTPException, status # to create a fastapi app and to handle requests
from fastapi.exceptions import RequestValidationError #handle validation errors
from fastapi.responses import JSONResponse # to handle JSON response
from fastapi.responses import HTMLResponse # to add html response to the endpoint
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates # to use jinja2 to handle html responses
from starlette.exceptions import HTTPException as StarletteHTTPException #FastAPI is based on Starlette for error handling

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

using_html_response = False
using_jinja2_templates = not using_html_response

if using_html_response:
    #decorator to define a route for the root endpoint
    @app.get("/", response_class=HTMLResponse, include_in_schema=False) #to hide the directory from the docs we can use include_in_schema=False
    @app.get("/posts", response_class=HTMLResponse, include_in_schema=False) #we want to return html response for this endpoint as well we can stack decorators to def
    def home(request: Request):
        return f"<h1>{posts[0]['title']}</h1>"

elif using_jinja2_templates:
    @app.get("/", include_in_schema=False, name="home")
    @app.get("/posts", include_in_schema=False, name="posts")
    def home(request: Request):
        return templates.TemplateResponse(request, "home.html", {"posts": posts, "title": "Home"})


@app.get("/api/posts") #this will consume the API
def get_posts():
    return posts

@app.get("/posts/{post_id}", include_in_schema = False) #fronted for people looking into the site
def post_page(request: Request, post_id: int):
    for post in posts:
        if post.get("id")== post_id:
            title = post['title'][:50]
            return templates.TemplateResponse(request, "post.html", {"post": post, "title": title})
    # return {"error": {"post not found"}} #because otherwise we would get code 200 which means "OK" but it's not
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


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