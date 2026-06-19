from bson.json_util import dumps
from json import loads
import functools
from starlette.responses import JSONResponse
from datetime import datetime


def _serialize(data):
    """
    Recursively convert all instances of {'$oid': 'value'} to 'value' and all datetime objects
    to strings in the format "%Y-%m-%d %H:%M:%S %z" in a nested dictionary or list.
    """
    if isinstance(data, dict):
        # Convert ObjectId
        if '$oid' in data:
            return data['$oid']
        if '$date' in data:
            return str(data['$date'])
        # Convert datetime
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.strftime("%Y-%m-%d %H:%M:%S %z")
            else:
                data[key] = _serialize(value)
        return data
    
    elif isinstance(data, list):
        return [_serialize(item) for item in data]
    
    # If data is neither dict nor list, return it as is
    return data


async def parse_json(obj) -> dict:
    data = loads(dumps(obj))
    serialized_data = _serialize(data)
    return serialized_data


def check_request_data(fields: list, req_type: str):
    """Method Decorator to check available fields in a Request

    Args:
        fields (list): List of data needed for the request
        req_type (str, optional): Type of data needed Available Values are "data", "query", "json". Defaults to "json".
    """

    def outer(endpoint):
        @functools.wraps(endpoint)
        async def inner(self, request, **kwargs):
            try:
                if req_type == "form":
                    body = await request.form()
                elif req_type == "json":
                    body = await request.json()
                elif req_type == "query":
                    body = request.query_params
                else:
                    return JSONResponse(content={"message": f"Server Error", "status": False}, status_code=505)
            except ValueError as e:
                print(e)
                return JSONResponse(content={"message": "Invalid request data", "status": False}, status_code=400)

            missing = []
            for i in fields:
                if i not in body:
                    missing.append(i)
            if missing:
                return JSONResponse(content={"message": f"Fields missing: {missing}", "status": False}, status_code=400)

            return await endpoint(self, request, **kwargs)

        return inner

    return outer
