from starlette.responses import JSONResponse

async def hello(request):
    return JSONResponse({"message": "Hello World", "status": True})
