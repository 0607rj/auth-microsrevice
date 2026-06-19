from datetime import datetime
from bson import ObjectId , SON
from datetime import timedelta
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.endpoints import HTTPEndpoint
from starlette.schemas import SchemaGenerator
from asyncstdlib.builtins import map as amap
from asyncstdlib.builtins import tuple as atuple
from pymongo import DESCENDING
from typing import List
from typing import Optional
from .social_login import FacebookSocialAuthDataClass, GoogleSocialAuthDataClass

from utils.db import client
from utils.api_support import check_request_data, parse_json
from utils.security import jwt_authentication, refresh_to_access, loose_jwt_auth

from utils.s3 import s3Client, AWS_STORAGE_BUCKET_NAME, AWS_BASE_URL


schemas = SchemaGenerator({"openapi": "3.0.0", "info": {"title": "Authentication APIs", "version": "1.0"}})

def schema_gen(request):
    return schemas.OpenAPIResponse(request=request)

# Authentication endpoints
class GoogleAuthEndpoint(HTTPEndpoint):

    @check_request_data(
        fields=[
            "auth_token",
        ],
        req_type="json"
    )
    async def post(self, request: Request):
        request_body = await request.json()
        auth_token = request_body.get("auth_token")
        device_id = request_body.get("device_id", None)
        fcm_token = request_body.get("fcm_token", None)
        print(auth_token)
        data_class = GoogleSocialAuthDataClass(auth_token=auth_token, device_id=device_id, fcm_token=fcm_token)
        res, mes = await data_class.is_valid(raise_exception=False)

        if not res:
            return JSONResponse(content=mes, status_code=401)

        type_of_res = mes.pop("type")
        status = {"login": 200, "register": 201, "failed": 401}
        return JSONResponse(content=mes, status_code=status[type_of_res])


class FacebookAuthEndPoint(HTTPEndpoint):
    @check_request_data(
        fields=[
            "auth_token",
        ],
        req_type="json"
    )
    async def post(self, request):
        """
            responses:
                200:
                    description: Successful Login Response
                    examples:
                        {
                                "message": "Successfully Logged In",
        "status": true,
        "data": {
            "profile": {
                "email": "john.doe@example.com",
                "channel_name": "johndoe",
                "area_of_expert": "",
                "name": "John Doe",
                "provider": "facebook",
                "bio": "",
                "web_address": "",
                "location": "",
                "profile_picture": "https://myworld2021.s3.amazonaws.com/user_files/60a7ced5c45cdf274b95c415/profile/picture1621610200253.jpg",
                "id": "ID774986050000000000",
                "follower_count": 1,
                "following_count": 0
            },
            "token": {
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ0eXAiOiJyZWZyZXNoIiwiZXhwIjoxNjIxOTIzNDA0LCJpYXQiOjE2MjE2NjQyMDQsImlkIjoiNjBhN2NlZDVjNDVjZGYyNzRiOTVjNDE1IiwianRpIjoibFh4a2tJaEJWSGgwT1N5WGd4dEZhS2cvNWJKbVVnQWVQL1ZGV1UxTm0xST0ifQ.Qv8hC5TCqJDfF5oAr6aGrRV2Z-wJrkmX8xB5nCECAsY",
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ0eXAiOiJhY2Nlc3MiLCJleHAiOjE2MjE3NTA2MDQsImlkIjoiNjBhN2NlZDVjNDVjZGYyNzRiOTVjNDE1IiwianRpIjoibFh4a2tJaEJWSGgwT1N5WGd4dEZhS2cvNWJKbVVnQWVQL1ZGV1UxTm0xST0ifQ.7wuincHFtFCNaAOuHSTxCkxZuHs1z07PdYDesIlkbvU"
            }
        }                        }

                201:
                    description: Successful Registration Response
                    examples:
                        {
                             "message": "Successfully Registered",
        "status": true,
        "data": {
            "profile": {
                "email": "john.doe@example.com",
                "channel_name": "johndoe",
                "area_of_expert": "",
                "name": "John Doe",
                "provider": "facebook",
                "bio": "",
                "web_address": "",
                "location": "",
                "profile_picture": "https://myworld2021.s3.amazonaws.com/user_files/60a7ced5c45cdf274b95c415/profile/picture1621610200253.jpg",
                "id": "ID774986050000000000",
                "follower_count": 1,
                "following_count": 0
            },
            "token": {
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ0eXAiOiJyZWZyZXNoIiwiZXhwIjoxNjIxOTIzNDA0LCJpYXQiOjE2MjE2NjQyMDQsImlkIjoiNjBhN2NlZDVjNDVjZGYyNzRiOTVjNDE1IiwianRpIjoibFh4a2tJaEJWSGgwT1N5WGd4dEZhS2cvNWJKbVVnQWVQL1ZGV1UxTm0xST0ifQ.Qv8hC5TCqJDfF5oAr6aGrRV2Z-wJrkmX8xB5nCECAsY",
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ0eXAiOiJhY2Nlc3MiLCJleHAiOjE2MjE3NTA2MDQsImlkIjoiNjBhN2NlZDVjNDVjZGYyNzRiOTVjNDE1IiwianRpIjoibFh4a2tJaEJWSGgwT1N5WGd4dEZhS2cvNWJKbVVnQWVQL1ZGV1UxTm0xST0ifQ.7wuincHFtFCNaAOuHSTxCkxZuHs1z07PdYDesIlkbvU"
            }
        }
                        }
                400:
                    description: Login or Registration Failed
                    examples:
                        {
                            "message": "The id_token is invalid or expired. Please login again.",
                            "status": false
                        }
        """
        request_body = await request.json()
        auth_token = request_body.get("auth_token")
        data_class = FacebookSocialAuthDataClass(auth_token=auth_token)
        res, mes = await data_class.is_valid(auth_token)
        if not res:
            return JSONResponse(content=mes, status_code=401)

        type_of_res = mes.pop("type")
        status = {"login": 200, "register": 201, "failed": 401}
        return JSONResponse(content=mes, status_code=status[type_of_res])
        # user=jwt.decode(auth_token, "th3s3ss4cr4t", algorithms=["HS256"])
        # return JSONResponse({"result":user})


class RefreshToken(HTTPEndpoint):
    @check_request_data(
        fields=[
            "refresh",
        ],
        req_type="json"
    )
    async def post(self, request: Request):
        """
        responses:
            200:
                description: Refreshed Token
                examples:
                    {
                        "message": "Token Refreshed",
                        "status": true,
                        "data": {
                            "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ0eXAiOiJhY2Nlc3MiLCJleHAiOjE2MjE3NTEyNjAsImlkIjoiNjBhN2NlZDVjNDVjZGYyNzRiOTVjNDE1IiwianRpIjoiY0ZGWGxPdVdHcWdCd080ckZaeitHSlduS3g3MGlIQ3B4ZkhHNjlKdHhBMD0ifQ.SFJg5FvbmFgL3d0LnCKNubu_YIY9wjyD24_ZiYd0BXM"
                        }
                    }
            400:
                description: Login or Registration Failed
                examples:
                    {
                        "message": "Error Message",
                        "status": false
                    }
        """
        refresh = (await request.json()).get("refresh")

        try:
            access = await refresh_to_access(refresh)
        except Exception as e:

            return JSONResponse(
                content={"message": "Invalid Token - " + str(e), "status": False}, status_code=400
            )

        return JSONResponse(content={"message": "Token Refreshed", "status": True, "data": {"access": access}})


class Profile(HTTPEndpoint):
    fields = dict.fromkeys(
        [
            "id",
            "email",
            "name",
            "bio",
            "web_address",
            "channel_name",
            "area_of_expert",
            "profile_picture",
            "location",
            "provider",
            "following",
            "follower",
            "created_at",
            "updated_at",
        ],
        True,
    )

    @jwt_authentication
    async def get(self, request: Request):
        
        user_object = client.auth.profile.find_one({"_id": ObjectId(request.user_id)})

        followers = user_object.pop("follower")
        following = user_object.pop("following")
        obj = await parse_json(user_object)

        obj.update({"follower_count": len(followers), "following_count": len(following)})

        return JSONResponse(
            content={"data": obj, "status": True, "message": "Data Extracted"}, status_code=200
        )

    @jwt_authentication
    async def post(self, request):
        data = await request.json()

        channel_name = data.get("channel_name").strip()

        if not channel_name:
            return JSONResponse(content={"message": "Key Channel Name Required", "status": False}, status_code=400)

        existing_user = client.auth.profile.find_one({"channel_name": channel_name}, {"channel_name": True})
        if existing_user:
            return JSONResponse(content={"message": "Channel Name Exists", "status": False}, status_code=302)


        update_channel_name = client.auth.profile.update_one({"_id": ObjectId(request.user_id)}, {"$set": {"channel_name": channel_name}})
        return JSONResponse(content={"message": "Channel Name Accepted", "status": True}, status_code=202)

    @jwt_authentication
    async def put(self, request: Request):
        request_data = await request.json()
        keys = ["bio", "web_address", "channel_name", "area_of_expert", "name", "location", "profile_picture"]
        
        updates = {}
        for key in keys:
            if request_data.get(key):
                value = request_data.get(key)
                if key == "bio":
                    if not isinstance(value, str):
                        return JSONResponse(content={"status": False, "message": "Invalid bio format"}, status_code=400)
                elif key == "web_address":
                    if not isinstance(value, str) or not value.startswith("https"):
                        return JSONResponse(content={"status": False, "message": "Invalid web_address format"}, status_code=400)
                elif key == "channel_name":
                    if not isinstance(value, str):
                        return JSONResponse(content={"status": False, "message": "Invalid channel_name format"}, status_code=400)
                elif key == "area_of_expert":
                    if not isinstance(value, list):
                        return JSONResponse(content={"status": False, "message": "Invalid area_of_expert format, expected a list"}, status_code=400)
                    
                    if len(value) > 3:
                        return JSONResponse(content={"status": False, "message": "Only 3 categories are allowed"}, status_code=400)
                    
                    subcategory_slugs = set()

                    for item in value:
                        if not isinstance(item, dict):
                            return JSONResponse(content={"status": False, "message": "Each area_of_expert item must be a dictionary"}, status_code=400)

                        # Validate required fields
                        if "text" not in item or "category" not in item or "subcategory" not in item:
                            return JSONResponse(content={"status": False, "message": "Each area_of_expert item must include 'text', 'category', and 'subcategory'"}, status_code=400)

                        # Validate category
                        category = item["category"]
                        if not isinstance(category, dict) or "slug" not in category or "name" not in category:
                            return JSONResponse(content={"status": False, "message": "Invalid category format"}, status_code=400)

                        # Validate subcategory
                        subcategory = item["subcategory"]
                        if not isinstance(subcategory, dict) or "slug" not in subcategory or "name" not in subcategory:
                            return JSONResponse(content={"status": False, "message": "Invalid subcategory format"}, status_code=400)

                        # Check for duplicate subcategories
                        if subcategory["slug"] in subcategory_slugs:
                            return JSONResponse(content={"status": False, "message": f"Duplicate subcategory slug: {subcategory['slug']}"}, status_code=400)
                        
                        subcategory_slugs.add(subcategory["slug"])

                    if len(subcategory_slugs) > 3:
                        return JSONResponse(content={"status": False, "message": "Each category can only have up to 3 unique subcategories"}, status_code=400)                
                elif key == "name":
                    if not isinstance(value, str):
                        return JSONResponse(content={"status": False, "message": "Invalid name format"}, status_code=400)
                elif key == "location":
                    if not isinstance(value, str):
                        return JSONResponse(content={"status": False, "message": "Invalid location format"}, status_code=400)
                elif key == "profile_picture":
                    if not isinstance(value, str) or not value.startswith("https"):
                        return JSONResponse(content={"status": False, "message": "Invalid profile_picture format"}, status_code=400)
                    
                updates.update({key: value})
        
        if updates:
            try:
                client.auth.profile.update_one({"_id": ObjectId(request.user_id)}, {"$set": updates})
                return JSONResponse(content={"status": True, "message": "Updated"}, status_code=200)
            except Exception as e:
                return JSONResponse(content={"status": False, "message": f"Internal Server error: {str(e)}"}, status_code=500)

        return JSONResponse(content={"status": False, "message": "Not updated"}, status_code=400)


    @jwt_authentication
    async def delete(self, request):
        client.auth.profile.delete_one({"_id": request.user_id})

        return JSONResponse(content={"message": "Deleted User", "status": True}, status_code=200)


class PublicProfile(HTTPEndpoint):
    fields = dict.fromkeys( 
        [
            "_id",
            "email",
            "name",
            "bio",
            "web_address",
            "channel_name",
            "area_of_expert",
            "profile_picture",
            "verified",
            "location",
            "provider",
            "follower",
            "following",
        ],
        True,
    )

    @loose_jwt_auth
    @check_request_data(
        fields=[
            "id",
        ],
        req_type="query",
    )
    async def get(self, request: Request):
        # import pdb; pdb.set_trace()
        user_object = client.auth.profile.find_one({"_id": ObjectId(request.query_params.get("id"))}, self.fields)

        if not user_object:
            return JSONResponse(content={"message": "User not found", "status": False}, status_code=404)
        
        followers = user_object.pop("follower")
        following = user_object.pop("following")

        obj = await parse_json(user_object)

        obj.update({
            "follower_count": len(followers),
            "following_count": len(following)
        })
        if request.is_authenticated():
            obj.update({"is_following": True if request.user_id in followers else False})

        return JSONResponse(content={"data": obj, "message": "Data Extracted", "status": True}, status_code=200)


class PublicProfileMedia(HTTPEndpoint):
    fields = dict.fromkeys(["_id"], True)

    @check_request_data(
        fields=[
            "id",
        ],
        req_type="query",
    )
    async def get(self, request: Request):
        # import pdb; pdb.set_trace()

        user_object = client.auth.profile.find_one({"_id": request.query_params.get("id")})

        if not user_object:
            return JSONResponse(content={"message": "User not found", "status": False}, status_code=404)

        id = user_object.get("_id")

        videos = client.videos.upload.find({"profile._id": id})
        """video_details=[]
        for i in videos:
            details=client.videos.upload.find_one({"_id":i["_id"]})
            #details["total_viewers"]=client.videos.views.find_one({"_id":{"$regex":i["_id"]}})
            video_details.append(details)"""

        # stories = client.stories.upload.find({"profile_id": id})
        rooms = client.myspace.rooms.find({"creator._id": id})

        # parse data to json
        videos = parse_json(videos)
        rooms = parse_json(rooms)

        obj = {
            "videos": list(videos),
            # "stories": list(stories),
            "rooms": list(rooms),
        }

        return JSONResponse(
            content={"data": obj, "message": "Media Extracted for " + id, "status": True}, status_code=200
        )


class PublicProfileMediaLive(HTTPEndpoint):
    """
    This class returns the Live Room list of the creator having ID = id
    API: auth.joinmyworld.live/api/profile/media/live?id:<id_value>

    eg. auth.joinmyworld.live/api/profile/media/live?id=ID011476680000000811
    """

    fields = dict.fromkeys(["_id"], True)

    @check_request_data(
        fields=[
            "id",
        ],
        req_type="query",
    )
    async def get(self, request: Request):
        user_object = client.auth.profile.find_one({"_id": ObjectId(request.query_params.get("id"))})

        if not user_object:
            return JSONResponse(content={"message": "User not found", "status": False}, status_code=404)

        id = user_object.get("_id")
        live_rooms = client.myspace.rooms.find({"creator._id": id, "live": True})
        live_rooms = list(await parse_json(live_rooms))
        obj = {"rooms": live_rooms}
        return JSONResponse(
            content={"data": obj, "message": "Live Rooms of the User having ID " + str(id), "status": True}, status_code=200
        )


class PublicProfileMediaUpcoming(HTTPEndpoint):
    """
    This class returns the Upcoming Room list of the creator having ID = id
    API: auth.joinmyworld.live/api/profile/media/upcoming?id:<id_value>

    eg. auth.joinmyworld.live/api/profile/media/upcoming?id=ID011476680000000811
    """

    fields = dict.fromkeys(["_id"], True)

    @check_request_data(
        fields=[
            "id",
        ],
        req_type="query",
    )
    async def get(self, request: Request):
        user_object = client.auth.profile.find_one({"_id": ObjectId(request.query_params.get("id"))})

        if not user_object:
            print("no user")
            return JSONResponse(content={"message": "User not found", "status": False}, status_code=404)

        id = user_object.get("_id")
        rooms = client.myspace.rooms.find({"creator._id": id})
        print(rooms)
        rooms = await parse_json(rooms)
        # print(rooms)
        upcoming_rooms = []
        for room in rooms:
            # print(room)
            if datetime.fromtimestamp(room["schedule"] / 1000) > datetime.now():
                upcoming_rooms.append(room)
        obj = {"rooms": upcoming_rooms}
        
        return JSONResponse(
            content={"data": obj, "message": "Upcoming Rooms of the User having ID " + str(id), "status": True},
            status_code=200,
        )


class PublicProfileMedia2(HTTPEndpoint):
    fields = dict.fromkeys(["_id", "email", "name"])

    @loose_jwt_auth
    @check_request_data(fields=["id"], req_type="query")
    async def get(self, request: Request):
        user_object = client.auth.profile.find_one({"_id": request.query_params.get("id")})

        if not user_object:
            return JSONResponse(content={"message": "User not found", "status": False}, status_code=404)

        data = user_object.get("_id")
        return JSONResponse(content={"message": "Data", "data": data, "status": True}, status_code=200)


# Follow APIs
class Following(HTTPEndpoint):
    DATA_STORED = {"_id": True, "channel_name": True, "name": True, "email": True, "profile_picture": True}

    # @jwt_authentication
    @check_request_data(fields=["id"], req_type="query")
    async def get(self, request: Request):
        # Fetch the following list of the user
        profile = client.auth.profile.find_one(
            {"_id": ObjectId(request.query_params.get("id"))},
            {"following": True}
        )

        if not profile or not profile.get("following"):
            return JSONResponse(
                content={
                    "message": "User doesn't exist, or they have no following",
                    "status": False,
                },
                status_code=404,
            )

        following = list(map(ObjectId, profile["following"]))

        # Fetch the profiles of users the person is following
        users_following = list(client.auth.profile.find({"_id": {"$in": following}}, self.DATA_STORED))

        # Manually handle the user data and convert it to a dictionary
        following_data = [
            {
                "_id": str(user["_id"]),
                "channel_name": user.get("channel_name", ""),
                "name": user.get("name", ""),
                "email": user.get("email", ""),
                "profile_picture": user.get("profile_picture", ""),
            }
            for user in users_following
        ]

        return JSONResponse(
            content={
                "message": "Following List",
                "status": True,
                "data": following_data,
            },
            status_code=200,
        )
        
    @jwt_authentication
    @check_request_data(
        fields=[
            "id",
        ],
        req_type="json"
    )
    async def post(self, request):
        request_body = await request.json()
        to_id = request_body.get("id")
        print(request.user_id)
        
        # Fetch the current user
        user = client.auth.profile.find_one({"_id": ObjectId(request.user_id)})
        if not user:
            return JSONResponse(
                content={"message": "User making the request is not found", "status": False},
                status_code=400,
            )
        
        # Fetch the user to follow
        follow_user = client.auth.profile.find_one({"_id": ObjectId(to_id)})
        if not follow_user:
            return JSONResponse(
                content={"message": "User you're trying to follow does not exist", "status": False},
                status_code=404,
            )
        
        # Check if already following and update
        if not client.auth.profile.find_one({"_id": ObjectId(request.user_id), "following": to_id}):
            client.auth.profile.update_one(
                {"_id": ObjectId(request.user_id)},
                {"$push": {"following": to_id}},
                upsert=False,
            )
        
        # Check if already a follower and update
        if not client.auth.profile.find_one({"_id": ObjectId(to_id), "follower": request.user_id}):
            client.auth.profile.update_one(
                {"_id": ObjectId(to_id)},
                {"$push": {"follower": request.user_id}},
                upsert=False,
            )
            
            # Check follower count for verification
            user_object = client.auth.profile.find_one({"_id": ObjectId(to_id)})
            followers_count = len(user_object.get("follower", []))  # Handle potential None
            
            if followers_count > 999:
                client.auth.profile.update_one(
                    {"_id": ObjectId(to_id)},
                    {"$set": {"verified": True}},
                    upsert=False,
                )
        
        return JSONResponse(
            content={"message": "User Followed", "status": True},
            status_code=200,
        )
        
    @jwt_authentication
    @check_request_data(
        fields=[
            "id",
        ],req_type="json"
    )
    async def delete(self, request):
        from_id = request.user_id
        to_id = (await request.json()).get("id")

        client.auth.profile.find_one_and_update({"_id": ObjectId(to_id)}, {"$pull": {"follower": from_id}})

        client.auth.profile.find_one_and_update({"_id": ObjectId(from_id)}, {"$pull": {"following": to_id}})

        return JSONResponse(content={"message": "Unfollowed", "status": True, "data": to_id}, status_code=200)

class Followers(HTTPEndpoint):
    # @jwt_authentication
    # @loose_jwt_auth
    @check_request_data(fields=["id"], req_type="query")
    async def get(self, request: Request):
        follower = client.auth.profile.find_one({"_id": ObjectId(request.query_params.get("id"))}, {"follower": True})
        
        if not follower:
            return JSONResponse(
                content={
                    "message": "User Does not Exist",
                    "status": False,
                },
                status_code=404,
            )
        
        # Extract the list of follower IDs
        followers_ids = follower.get("follower", [])
        
        if not followers_ids:
            return JSONResponse(
                content={
                    "message": "No followers found",
                    "status": False,
                },
                status_code=404,
            )
        
        # Find the profiles of the followers
        users_follower_cursor = client.auth.profile.find({"_id": {"$in": list(map(ObjectId, followers_ids))}}, Following.DATA_STORED)
        
        # Convert the cursor into a list and parse the results
        users_follower = list(users_follower_cursor)
        
        # If no users were found
        if not users_follower:
            return JSONResponse(
                content={
                    "message": "Followers not found",
                    "status": False,
                },
                status_code=404,
            )
        
        # Return the followers list after parsing the data
        return JSONResponse(
            content={
                "message": "Followers List",
                "status": True,
                "data": await atuple(amap(parse_json, users_follower)),
            },
            status_code=200,
        )


def response(data: dict, status_code: int = 200) -> JSONResponse:
    print(data)
    return JSONResponse(content=data, status_code=status_code)

def validate_categories(collection, obj):
    for branch_slug, categories in obj.items():
        # Find branch with its categories and subcategories in one query
        branch = collection.find_one({"slug": branch_slug}, {"category": 1})
        
        if not branch:
            return False, f"Branch '{branch_slug}' does not exist."
        print(f"Branch '{branch_slug}' exists.")

        category_dict = {cat["slug"]: cat.get("subs", []) for cat in branch.get("category", [])}

        for category_slug, sub_slugs in categories.items():
            if category_slug not in category_dict:
                return False, f"Category '{category_slug}' under Branch '{branch_slug}' does not exist."

            # Extract existing subcategories for this category
            existing_sub_slugs = {sub["slug"] for sub in category_dict[category_slug]}

            for sub_slug in sub_slugs:
                if sub_slug not in existing_sub_slugs:
                    return False, f"Subcategory '{sub_slug}' under Category '{category_slug}' in Branch '{branch_slug}' does not exist."

    return True, "All items exist."

    

class SaveUserUsingDeviceId(HTTPEndpoint):
    @check_request_data(fields=["device_id", "language", "categories", "profile_of_interest"], req_type="json")
    async def post(self, request: Request):
        try:
            body = await request.json()
            device_id = body.get("device_id")
            categories = body.get("categories", {})
            language = body.get("language", "en")
            profile_of_interest = body.get("profile_of_interest", [])

            # Validate required fields
            if not device_id:
                return JSONResponse({"message": "device_id is required"}, status_code=400)

            # Validate categories
            status, message = validate_categories(client.categories.branches, categories)
            if not status:
                return JSONResponse({"message": message}, status_code=400)

            # Try to update the existing user
            updated_user = client.categories.users.find_one_and_update(
                {"device_id": device_id},
                {"$set": {"categories": categories, "language": language, "profile_of_interest": profile_of_interest}},
                return_document=True  # Ensures the updated document is returned
            )

            if updated_user:
                return JSONResponse(
                    {"message": "User updated successfully", "id": str(updated_user["_id"])},
                    status_code=200
                )

            # If user doesn't exist, create a new one
            new_user = client.categories.users.insert_one(
                {
                    "device_id": device_id,
                    "categories": categories,
                    "language": language,
                    "profile_of_interest": profile_of_interest,
                    "created_at": datetime.now(),
                }
            )

            return JSONResponse({"message": "User created successfully", "id": str(new_user.inserted_id)}, status_code=201)

        except Exception as e:
            print(f"Error in process of onboarding: {e}")
            return JSONResponse({"message": "Internal Server Error"}, status_code=500)



def build_pipeline(selected_categories):
    return [
        # Match profiles with at least one category in selected_categories
        {
            "$match": {
                "area_of_expert": {
                    "$elemMatch": {
                        "category.id": { "$in": selected_categories }
                    }
                }
            }
        },
        # Add follower_count field
        {
            "$addFields": { 
                "follower_count": { "$size": { "$ifNull": ["$follower", []] } }
            }
        },
        # Calculate the average score
        {
            "$addFields": { 
                "average_score": {
                    "$avg": [
                        { "$ifNull": ["$follower_count", 0] }, 
                        { "$ifNull": ["$rooms_created", 0] }
                    ]
                }
            }
        },
        # Assign ranks
        { 
            "$setWindowFields": {
                "sortBy": { "average_score": -1 },
                "output": {
                    "rank": { "$rank": {} }
                }
            }
        },
        # Limit to top 10 profiles
        { "$limit": 10 },
        # Lookup live rooms
        {
            "$lookup": {
                "from": "myspace.rooms",
                "localField": "email",
                "foreignField": "admin",
                "as": "live_rooms"
            }
        },
        # Extract live room info
        {
            "$addFields": {
                "live_room": {
                    "$arrayElemAt": [
                        {
                            "$filter": {
                                "input": "$live_rooms",
                                "as": "room",
                                "cond": { "$eq": ["$$room.live", True] }
                            }
                        },
                        0
                    ]
                }
            }
        },
        # Project required fields
        {
            "$project": {
                "_id": 1,
                "user_id": 1,
                "channel_name": 1,
                "name": 1,
                "email": 1,
                "area_of_expert": 1,  # Include categories
                "follower_count": 1,
                "rooms_created": 1,
                "average_score": 1,
                "rank": 1,
                "is_live": { "$cond": [{ "$ifNull": ["$live_room", False] }, True, False] },
                "live_room_id": "$live_room._id",
                "bio": 1,
                "web_address": 1,
                "location": 1,
                "profile_picture": 1
            }
        }
    ]


# class TopProfilesEndpoint(HTTPEndpoint):
#     async def get(self, request: Request):
#         try:
#             # Parse selected categories from query parameters
#             selected_categories = request.query_params.getlist("selected_categories")
            
#             # Build the aggregation pipeline
#             pipeline = build_pipeline(selected_categories)
            
#             # Execute the aggregation pipeline
#             profiles_collection = client.auth.profile
#             top_profiles = profiles_collection.aggregate(pipeline)
#             print(top_profiles)
#             # Format the result
#             result = [
#                 {
#                     "id": str(profile["_id"]),
#                     "user_id": profile.get("user_id"),
#                     "name": profile.get("name"),
#                     "profile_picture": profile.get("profile_picture"),
#                     "is_live": profile.get("is_live"),
#                     "live_room_id": str(profile.get("live_room_id")) if profile.get("live_room_id") else None,
#                     "rank": profile.get("rank"),
#                     "area_of_expert":profile.get("area_of_expert"),
#                     # Process categories and their IDs
#                     "categories": [
#                         {
#                             "category_name": expert["category"]["name"],
#                             "category_id": expert["category"]["id"]
#                         }
#                         for expert in profile.get("area_of_expert", [])
#                         if "category" in expert and "name" in expert["category"] and "id" in expert["category"]
#                     ]
#                 }
#                 for profile in top_profiles
#             ]
            
#             return JSONResponse({"message": "success", "data": result}, status_code=200)

#         except Exception as e:
#             print(f"Error retrieving top profiles: {e}")
#             return JSONResponse({"message": "An error occurred while processing the request."}, status_code=500)


class TopProfilesEndpoint(HTTPEndpoint):
    async def get(self, request: Request):
        try:
            user_id = request.query_params.get("user_id", None)
            device_id = request.query_params.get("device_id", None)

            users_collection = client.auth.profile
            preferred_categories, preferred_subcategories, already_following = self.extract_user_preferences(user_id=user_id, device_id=device_id)

            pipeline = self.build_aggregation_pipeline(preferred_categories, preferred_subcategories, already_following)
            top_profiles_cursor = users_collection.aggregate(pipeline)
            top_profiles = list(top_profiles_cursor)

            for profile in top_profiles:
                profile["_id"] = str(profile["_id"])

            return JSONResponse({"message": "success", "data": top_profiles}, status_code=200)

        except Exception as e:
            print(f"Error retrieving top profiles: {e}")
            return JSONResponse({"message": "An error occurred while processing the request."}, status_code=500)

    def extract_user_preferences(self, user_id=None, device_id=None):
        preferred_categories, preferred_subcategories = set(), set()
        already_following = set()
        print(user_id, "user_id")
        print(device_id, "device_id")
        if user_id:
            user_id = ObjectId(user_id)
            users_collection = client.auth.profile

            user = users_collection.find_one(
                {"_id": user_id},
                {"area_of_expert": 1, "area_of_interest": 1, "following": 1}
            )
            
            if not user:
                return list(preferred_categories), list(preferred_subcategories), already_following
        
            for expert in user.get("area_of_expert", []):
                if "category" in expert and "slug" in expert["category"]:
                    preferred_categories.add(expert["category"]["slug"])
                if "subcategory" in expert and "slug" in expert["subcategory"]:
                    preferred_subcategories.add(expert["subcategory"]["slug"])

            for categories in user.get("area_of_interest", {}).values():
                for category_slug, subcategories in categories.items():
                    preferred_categories.add(category_slug)
                    preferred_subcategories.update(subcategories)
            already_following.update(user.get("following", []))
            already_following.add(str(user_id))
            
            return list(preferred_categories), list(preferred_subcategories), already_following
        elif device_id:

            device_collection = client.categories.users
            device = device_collection.find_one({"device_id": device_id}, {"categories": 1, "profile_of_interest": 1,})
            
            if not device:
                return list(preferred_categories), list(preferred_subcategories), already_following

            for categories in device.get("categories", {}).values():
                for category_id, subcategories in categories.items():
                    preferred_categories.add(category_id)
                    preferred_subcategories.update(subcategories)

            already_following.update(device.get("profile_of_interest", []))
            
            return list(preferred_categories), list(preferred_subcategories), already_following
        else:
            return list(preferred_categories), list(preferred_subcategories), already_following


    def build_aggregation_pipeline(self, preferred_categories, preferred_subcategories, already_following):
        return [
            {"$match": {"_id": {"$nin": [ObjectId(uid) for uid in already_following]}}},

            {"$addFields": {
                "followers_count": {"$size": {"$ifNull": ["$follower", []]}},
                "engagement_score": {
                    "$add": [
                        {"$multiply": [{"$size": {"$ifNull": ["$follower", []]}}, 0.5]},
                        {"$multiply": ["$rooms_created", 1.2]},
                        {"$cond": {"if": {"$gte": ["$updated_at", datetime.now() - timedelta(days=7)]}, "then": 5, "else": 0}}
                    ]
                }
            }},

            {"$sort": {"engagement_score": -1}},
            {"$limit": 30},

            {"$lookup": {"from": "myspace.rooms", "localField": "email", "foreignField": "admin", "as": "live_rooms"}},
            {"$addFields": {
                "live_room": {
                    "$arrayElemAt": [
                        {
                            "$filter": {
                                "input": "$live_rooms",
                                "as": "room",
                                "cond": {"$eq": ["$$room.live", True]}
                            }
                        },
                        0
                    ]
                }
            }},

            {"$facet": {
                "priority_profiles": [
                    {"$match": {"$or": [
                        {"area_of_expert.category.slug": {"$in": preferred_categories, "$ne": "undefined"}},
                        {"area_of_expert.subcategory.slug": {"$in": preferred_subcategories, "$ne": "undefined"}}
                    ]}},
                    {"$sort": {"rank": -1, "_id": -1}},
                    {"$limit": 7}
                ],
                "random_profiles": [
                    {"$match": {}},  # Ensure we can select from all profiles
                    {"$sample": {"size": 10}}
                ]
            }},

            # Extract and count priority profiles
            {"$set": {
                "priority_count": {"$size": "$priority_profiles"},
                "priority_ids": {"$map": {"input": "$priority_profiles", "as": "p", "in": "$$p._id"}}
            }},

            {"$set": {
                "random_profiles": {
                    "$filter": {
                        "input": "$random_profiles",
                        "as": "profile",
                        "cond": {"$not": {"$in": ["$$profile._id", "$priority_ids"]}}
                    }
                }
            }},

            # Adjust random profiles dynamically to ensure total = 10
            {"$set": {
                "random_limit": {"$subtract": [10, {"$size": "$priority_profiles"}]},
                "random_profiles": {"$slice": ["$random_profiles", {"$subtract": [10, {"$size": "$priority_profiles"}]}]}
            }},

            # Merge final results
            {"$set": {
                "combined_profiles": {"$concatArrays": ["$priority_profiles", "$random_profiles"]}
            }},

            {"$unwind": "$combined_profiles"},
            {"$replaceRoot": {"newRoot": "$combined_profiles"}},

            {"$project": {
                "_id": 1,
                "user_id": 1,
                "channel_name": 1,
                "name": 1,
                "profile_picture": 1,
                "is_live": {"$cond": [{"$ifNull": ["$live_room", False]}, True, False]},
                "live_room_id": "$live_room._id",
                "rank": 1,
                "area_of_expert": 1
            }}
        ]




class GetPeopleRecommendation(HTTPEndpoint):
    @jwt_authentication
    async def get(self, request: Request):
        try:
            # Extract user_id from the authenticated request
            user_id = request.user_id
            print(request.user_id)
            # Fetch the user's profile to get their categories
            profiles_collection = client.auth.profile
            user_profile = client.auth.profile.find_one({"_id": ObjectId(request.user_id)})
            
            
            if not user_profile:
                return JSONResponse({"message": "User profile not found"}, status_code=404)

            # Extract the categories from the user's profile
            user_categories = [
                area.get('category', {}).get('id')  # Safely access category and its id
                for area in user_profile.get('area_of_expert', [])
                if area.get('category')  # Ensure 'category' exists in the area
            ]
            
            # Generate the pipeline using the user's categories
            pipeline = build_pipeline(user_categories)

            # Execute the aggregation pipeline to get recommendations
            recommended_profiles = profiles_collection.aggregate(pipeline)

            # Format the results
            result = [
                {
                    "id": str(profile["_id"]),
                    "user_id": profile.get("user_id"),
                    "name": profile.get("name"),
                    "profile_picture": profile.get("profile_picture"),
                    "is_live": profile.get("is_live"),
                    "live_room_id": str(profile.get("live_room_id")) if profile.get("live_room_id") else None,
                    "rank": profile.get("rank"),
                    "area_of_expert":profile.get("area_of_expert"),

                    # Process categories and their IDs
                    "categories": [
                        {
                            "category_name": expert["category"]["name"],
                            "category_id": expert["category"]["id"]
                        }
                        for expert in profile.get("area_of_expert", [])
                        if "category" in expert and "name" in expert["category"] and "id" in expert["category"]
                    ]
                }
                for profile in recommended_profiles
            ]



            return JSONResponse({"message": "success", "data": result}, status_code=200)

        except Exception as e:
            print(f"Error retrieving recommendations: {e}")
            return JSONResponse({"message": "An error occurred while processing the request."}, status_code=500)
        

class ProfilePictureUpload(HTTPEndpoint):
    @jwt_authentication
    async def put(self, request):
        try:
            form = await request.form()
            display_picture = form["display_picture"]

            # Generate a unique file name
            current_time = str(datetime.now())
            file_path = f"display-pictures/dp_{request.user_id}_{current_time}.jpg"

            # Upload to S3
            s3 = s3Client()
            s3.upload_fileobj(display_picture.file, AWS_STORAGE_BUCKET_NAME, file_path)

            # Update profile with new image URL
            image_url = f"{AWS_BASE_URL}{file_path}"
            client.auth.profile.update_one(
                {"_id": ObjectId(request.user_id)},
                {"$set": {"profile_picture": image_url}},
                upsert=False,
            )

            return JSONResponse(
                {"message": "Profile picture updated", "status": True, "image_url": image_url},
                status_code=200,
            )

        except Exception as e:
            print(f"Error: {str(e)}")
            return JSONResponse({"message": str(e), "status": False}, status_code=400)
        
class GetFriends(HTTPEndpoint):
    async def get(self, request: Request):
        try:
            query_user_id = request.query_params.get("user_id")
            user_id = query_user_id
            user = client.auth.profile.find_one({"_id": ObjectId(user_id)})
            if not user:
                return JSONResponse({"message": "User not found", "status": False}, status_code=404)

            following_ids = set(user.get("following", []))
            if not following_ids:
                return JSONResponse({"message": "No friends found", "data": [], "status": True}, status_code=200)

            # Fetch profiles of the users the current user is following
            friends_profiles = set(user.get("follower",[]))
            
            mutual_friends = list(following_ids.intersection(friends_profiles))
            users_follower_cursor = client.auth.profile.find({"_id": {"$in": list(map(ObjectId,mutual_friends))}}, Following.DATA_STORED)
        
        # Convert the cursor into a list and parse the results
            users_follower = list(users_follower_cursor)
            

            return JSONResponse({"message": "success", "mutual_friends": await atuple(amap(parse_json,mutual_friends)),"data": await atuple(amap(parse_json, users_follower)), "status": True}, status_code=200)

        except Exception as e:
            print(f"Error: {str(e)}")
            return JSONResponse({"message": str(e), "status": False}, status_code=400)


