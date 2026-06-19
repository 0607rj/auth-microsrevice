from pathlib import Path
from .local_settings import *
from server.urls import urlpatterns
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.applications import Starlette

BASE_DIR = Path(__file__).resolve().parent.parent

MIDDLEWARE = [
    Middleware(CORSMiddleware,allow_origins=["*"],allow_headers=["*"],allow_methods=["*"],allow_credentials=True),
    Middleware(ServerErrorMiddleware, debug=DEBUG),
]

app = Starlette(routes=urlpatterns, middleware=MIDDLEWARE)