from fastapi import FastAPI, Request # to create a fastapi app and to handle requests
from fastapi.responses import HTMLResponse # to add html response to the endpoint
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates # to use jinja2 to handle html responses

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


@app.get("/api/posts")
def get_posts():
    return posts

@app.get("/posts/{post_id}")
def get_post_page(post_id: int):
    for post in posts:
        if post["id"]== post_id:
            return post