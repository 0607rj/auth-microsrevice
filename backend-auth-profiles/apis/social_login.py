import facebook

from dataclasses import dataclass

from google.oauth2 import id_token
from google.auth.transport import requests
from bson import ObjectId
from datetime import datetime
from tempfile import NamedTemporaryFile
from utils.exceptions import AuthenticationError
from urllib.request import urlopen
from utils.db import client
from utils.security import generate_tokens
from utils.api_support import parse_json
import random


class Google:
    """Google class to fetch the user info and return it"""

    @staticmethod
    async def validate(auth_token):
        """
        validate method Queries the Google oAUTH2 api to fetch the user info
        """
        try:
            idinfo = id_token.verify_oauth2_token(auth_token, requests.Request())
            if "accounts.google.com" in idinfo["iss"]:
                return idinfo
        except Exception as e:
            print(e)
            return {"message": "The token is either invalid or has expired"}


async def generate_username(name):
    username = "".join(name.split(" ")).lower()
    user_obj = client.auth.profile.find_one({"channel_name": username}, {"_id"})

    if not user_obj:
        return username
    else:
        random_username = username + str(random.randint(0, 1000))
        return await generate_username(random_username)
    

async def merge_preferences(existing_interests, new_interests):
    """
    Merges new_interests into existing_interests while ensuring unique values in lists.
    """
    merged_interests = existing_interests.copy()  # Clone existing structure

    for branch_id, categories in new_interests.items():
        if branch_id not in merged_interests:
            # If branch_id doesn't exist, add it directly
            merged_interests[branch_id] = categories
        else:
            # Merge categories
            for category_id, subcategories in categories.items():
                if category_id not in merged_interests[branch_id]:
                    merged_interests[branch_id][category_id] = subcategories
                else:
                    # Merge lists at the category level
                    existing_items = set(merged_interests[branch_id][category_id])
                    new_items = set(subcategories)
                    merged_interests[branch_id][category_id] = list(existing_items | new_items)

    return merged_interests


async def register_social_user(user_id, email, name, picture, provider, device_id=None, fcm_token=None):
    try:
        user = client.auth.profile.find_one({"user_id": user_id})
    except Exception as e:
        print(e.__dict__)
        print(e.__class__)
        print(e.__module__)
        print(e.with_traceback())
        raise e
    if user:
        if provider == user["provider"]:

            followers = user.pop("follower")
            following = user.pop("following")

            user.update({"follower_count": len(followers), "following_count": len(following)})

            # If deviceId exists, merge onboarding preferences
            if "device_id_list" not in user:
                user["device_id_list"] = []

            if "area_of_interest" not in user:
                user["area_of_interest"] = {}

            if "profile_of_interest" not in user:
                user["profile_of_interest"] = []

            

            # If device_id is not in deviceList, add it and merge preferences
            if device_id and device_id not in user["device_id_list"]:

                # Merge preferences only if it's a new device
                onboarding_prefs = client.categories.users.find_one({"device_id": device_id})
                if onboarding_prefs:
                    area_of_interest = await merge_preferences(
                        user.get("area_of_interest", {}), onboarding_prefs.get("categories", {})
                    )
                    preferred_language = onboarding_prefs.get("language")
                    user["device_id_list"].append(device_id)
                    user["profile_of_interest"] = list(set(user.get("profile_of_interest", [])) | set(onboarding_prefs.get("profile_of_interest", [])))
                    
                    user.update({"area_of_interest": area_of_interest, "language": preferred_language})

                # Update user profile with new device list and preferences (if merged)

                
                client.auth.profile.update_one(
                    {"user_id": user_id}, 
                    {"$set": {"device_id_list": user["device_id_list"], "area_of_interest": user["area_of_interest"], "language": user["language"], "profile_of_interest": user["profile_of_interest"]}}
                )

            if fcm_token: 
                client.auth.profile.update_one(
                    {"user_id": user_id}, 
                    {"$set": {"fcm_token": fcm_token}}
                )
                user.update({"fcm_token": fcm_token})
            obj = await parse_json(user)

            return {
                "message": "Successfully Logged In",
                "status": True,
                "type": "login",
                "data": {"profile": obj, "token": await generate_tokens(str(obj.get("_id")))},
            }

        else:
            raise AuthenticationError(detail="Login using " + user["provider"])

    else:
        print("No user found")

        # Fetch onboarding preferences using deviceId
        area_of_interest={}
        language="en"
        device_id_list=[]
        profile_of_interest=[]
        if device_id:
            onboarding_prefs = client.categories.users.find_one({"device_id": device_id})
            if onboarding_prefs:
                area_of_interest = onboarding_prefs.get("categories", {})
                language = onboarding_prefs.get("language")
                device_id_list.append(device_id)
                profile_of_interest = onboarding_prefs.get("profile_of_interest", [])
                # client.auth.onboarding.delete_one({"device_id": device_id})  # Remove after using

        user = {
            "user_id": user_id,
            "device_id_list": device_id_list,
            "email": email,
            "channel_name": await generate_username(name),
            "area_of_expert": [],
            "area_of_interest": area_of_interest,
            "name": name,
            "provider": provider,
            "bio": "",
            "language": language,
            "web_address": "",
            "location": "",
            "follower": [],
            "following": [],
            "verified": False,
            "profile_picture": picture,
            "profile_of_interest": profile_of_interest,
            "fcm_token": fcm_token,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "rooms_created":0,
            "live":False
        }

        result = client.auth.profile.insert_one(user)
        obj = await parse_json(client.auth.profile.find_one({"_id": ObjectId(result.inserted_id)}))
        followers = obj.pop("follower")
        following = obj.pop("following")

        obj.update({"follower_count": len(followers), "following_count": len(following)})
        print("Registered inserted")
        return {
            "message": "Successfully Registered",
            "status": True,
            "type": "register",
            "data": {"profile": obj, "token": await generate_tokens(str(result.inserted_id))},

        }

@dataclass(init=True, repr=True)
class GoogleSocialAuthDataClass:
    auth_token: str
    device_id: str = None
    fcm_token: str = None

    async def is_valid(self, raise_exception: bool = True):
        try:
            output = await self.validate_auth_token(self.auth_token, self.device_id, self.fcm_token)
            print("done")
            return (True, output)
        except Exception as e:
            if raise_exception:
                raise e
            return (False, {"message": str(e), "status": False})

    async def validate_auth_token(self, auth_token, device_id=None, fcm_token=None):
        # import pdb; pdb.set_trace()
        user_data = await Google.validate(auth_token)

        try:
            user_data["sub"]
        except Exception as e:
            print(e)
            raise AuthenticationError(detail="The id_token is invalid or expired. Please login again.")

        user_id = user_data["sub"]
        email = user_data["email"]
        name = user_data["name"]
        profile_picture_url = user_data["picture"]

        provider = "google"

        # import pdb; pdb.set_trace()
        return await register_social_user(
            user_id=user_id, email=email, name=name, provider=provider, picture=profile_picture_url, device_id=device_id, fcm_token=fcm_token
        )


@dataclass(init=True, repr=True)
class FacebookSocialAuthDataClass:
    auth_token: str
    """Handles serialization of facebook related data"""
    fields = ["id,email,name"]

    async def is_valid(self, raise_exception: bool = True):
        try:
            output = await self.validate_auth_token(self.auth_token)
            return (True, output)
        except Exception as e:
            if raise_exception:
                raise e
            return (False, {"message": str(e), "status": False, "Here: ": "Yes"})

    async def validate_auth_token(self, auth_token):
        # print(access_token)
        # token={auth_token}
        access_token = auth_token
        graph = facebook.GraphAPI(access_token)
        fields = ["id,name,email,picture"]
        user_data = graph.get_object("me", fields=fields)
        try:
            user_id = user_data["id"]
            email = user_data["email"]
            name = user_data["name"]
            profile_picture_url = user_data["picture"]["data"]["url"]
            provider = "facebook"
            image_temp = NamedTemporaryFile(
                delete=True,
            )
            image_temp.write(urlopen(profile_picture_url).read())
            image_temp.seek(0)
            return await register_social_user(
                user_id=user_id, email=email, name=name, provider=provider, picture=image_temp
            )
        except Exception as e:
            print(e)
            raise AuthenticationError(detail="The id_token is invalid or expired. Please login again.")
