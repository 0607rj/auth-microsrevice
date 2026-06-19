from starlette.routing import Route, Mount

from .views import hello
from apis.urls import routes as api_routes

urlpatterns = [
    Route("/", hello, methods=["GET"]),
    Mount('/api', routes=api_routes),
]
