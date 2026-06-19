from starlette.routing import Route
from .views import ProfilePictureUpload, TopProfilesEndpoint, FacebookAuthEndPoint, GoogleAuthEndpoint, Profile, PublicProfile, PublicProfileMedia, PublicProfileMediaLive, PublicProfileMediaUpcoming, Following, Followers, RefreshToken, schema_gen, SaveUserUsingDeviceId, GetPeopleRecommendation, GetFriends
from functools import partial
routes = [
    Route("/auth/google", GoogleAuthEndpoint),
    Route("/refresh", RefreshToken),
    # Route("/auth/facebook", FacebookAuthEndPoint),
    Route("/public", PublicProfile),
    Route("/follower", Followers),
    Route("/following", Following),
    Route("/profile", Profile),
    Route("/profile/media/live", PublicProfileMediaLive),
    Route("/profile/media/upcoming", PublicProfileMediaUpcoming),
    Route("/profile/media", PublicProfileMedia),
    Route("/related_figures", GetPeopleRecommendation),
    Route("/device/user", SaveUserUsingDeviceId),
    Route("/top-profiles", TopProfilesEndpoint),
    # Route("/message", GetMessagesByUserID),
    Route("/schema", schema_gen, include_in_schema=False),

    Route("/profile/picture", ProfilePictureUpload),
    Route("/get_friends", GetFriends),
]
