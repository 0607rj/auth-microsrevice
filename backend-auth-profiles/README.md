# Authentication

## Base URL - https://auth.joinmyword.live

## Instance Name - Backend_Auth

## Live Branch Name - config

## Database used - auth

## Postman Collection - Authentication

## Details documents present in documents/ folder in confing branch

| Title and Path                             |                                               Request Body                                               |                        Response Body                        |
| :----------------------------------------- | :------------------------------------------------------------------------------------------------------: | :---------------------------------------------------------: |
| Access token Generation for Google Account |                                         {"auth_token":"string"}                                          |           user data with refressh and acess token           |
| Path - api/auth/google                     |                                                    -                                                     |                              -                              |
| Method - Post                              |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Refresh access tokem                       |                                           {"refresh":"string"}                                           |                      New access token                       |
| Path: api/user?id={user_id}                |                                                    -                                                     |                              -                              |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Details of Particular user                 |                                               Not required                                               |           user_data with refresh and acess token            |
| Path: api/user?id={user_id}                |                                                    -                                                     |                              -                              |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Get users Following                        |                                               Not required                                               |                user_data with message,status                |
| Path: api/following?id={user_id}           |                                                    -                                                     |      data {email,channel_name,name,profile_picture,id}      |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Get users followers                        |                                               Not required                                               |                user_data with message,status                |
| Path: api/follower?id={user_id}            |                                                    -                                                     |      data {email,channel_name,name,profile_picture,id}      |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Follow a new user                          |                                             {"id":"string"}                                              |               {Message:string,status:boolean}               |
| Path: api/following                        |                                                    -                                                     |                              -                              |
| Method : POST                              |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Unfollow a user                            |                                             {"id":"string"}                                              |        {Message:string,status:boolean,"data":string}        |
| Path: api/following                        |                                                    -                                                     |                              -                              |
| Method : DELETE                            |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Get Data of another user                   |                                               Not required                                               | all public data of users such as email profile_picture etc. |
| Path: api/public?id={user_id}              |                                                    -                                                     |                              -                              |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Onboarding Post Request                    |                     {device_id:string,language:string,sub_category:Array of strings}                     |                     {"message":string}                      |
| Path: api/device/user                      |                                                    -                                                     |                              -                              |
| Method : POST                              |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Onboarding Post Request                    |                     {device_id:string,language:string,sub_category:Array of strings}                     |                     {"message":string}                      |
| Path: api/device/user                      |                                                    -                                                     |                              -                              |
| Method : POST                              |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Get Profile Details                        |                                               Not required                                               |                    all details of user.                     |
| Path: api/profile                          |                                                    -                                                     |                              -                              |
| Method : GET                               |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Check channel name Exist                   |                                         {"channel_name":string}                                          |             {"message":string,"status":boolean}             |
| Path: api/profile                          |                                                    -                                                     |                              -                              |
| Method : POST                              |                                                    -                                                     |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Update Profile                             |                                               Not required                                               |                              -                              |
| Path: api/profile                          |                                                                                                          |                              -                              |
| Method : GET                               |                                                                                                          |                              -                              |
| -                                          |                                                                                                          |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
| Update Profile                             |                          {"channel_name": "string","area_of_expert": "string",                           |                              -                              |
| Path: api/profile                          |                          "name": "string","provider": "string","bio": "string",                          |                              -                              |
| Method : PUT                               |                "web_address": "string", "location": "string","profile_picture": "string"}                |                              -                              |
| -                                          | Note: Not all fields are required while sending the request,only the fields to be updated has to be sent |                              -                              |
| -------------------------------------      |                                 ----------------------------------------                                 |             ----------------------------------              |
