from boto3 import client, resource
import json
import firebase_admin
from firebase_admin import credentials, db
import os

class SNS:
    def __init__(self):
        self.sns_client = client('sns',
                aws_access_key_id = os.getenv("AWS_ACCESS_KEY"),
                aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY"),
                region_name = os.getenv("AWS_REGION_NAME"),
        )
        self.sns_resource = resource('sns',
                aws_access_key_id = os.getenv("AWS_ACCESS_KEY"),
                aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY"),
                region_name = os.getenv("AWS_REGION_NAME"),
        )

    def add_token(self, user):

        # Login Firebase, get firebase json file
        if not firebase_admin._apps:
            cred = credentials.Certificate(os.getenv("FIREBASE_CERTIFICATE"))

            firebase_admin.initialize_app(cred,{
                'databaseURL': os.getenv("FIREBASE_DATABASE_URL")
            })

    
        # Get User Token from firbase

        token = db.reference('/user/'+user+'/token').get()
        
        platform_application = "arn:aws:sns:ap-south-1:151342635097:app/GCM/Cessini"

        # Get All Users of Sns 
        res = self.sns_client.list_endpoints_by_platform_application(
                PlatformApplicationArn=platform_application
        )

        # Check User Already Exist

        user_already_exist = False
        user_arn = ""

        for i in res["Endpoints"]:
            if i["Attributes"]["UserId"]==user:
                user_already_exist = True
                user_arn = i["EndpointArn"]
                break

        # Update User Token
        if user_already_exist is True:
            platform_endpoint = self.sns_resource.PlatformEndpoint(user_arn)
            response = platform_endpoint.set_attributes(
                Attributes={
                    'Token': token,
                    'Enabled': 'True',
                }
            )

        # Add User if not Exist
        else:
            response = self.sns_client.create_platform_endpoint(
                PlatformApplicationArn = platform_application,
                Token = token,
                CustomUserData = user,
                Attributes = {
                    'UserId': user,
                    'Enabled': 'True',
                }
            )
    

class S3:
    def __init__(self):
        self.c = client('s3', aws_access_key_id = os.getenv("AWS_ACCESS_KEY"), aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY"),)

    def download_file(self, cloud_file, local_path):
        return self.c.download_file(
            os.getenv("AWS_STORAGE_BUCKET_NAME"),
            cloud_file,
            local_path
        )

    def upload_fileobj(self, cloud_file: str, file: object):
        self.c.upload_fileobj(file, os.getenv("AWS_STORAGE_BUCKET_NAME"), cloud_file, ExtraArgs={"ACL": os.getenv("AWS_DEFAULT_ACL"), })

        return "https://{0}.s3.amazonaws.com/{1}".format(
                    os.getenv("AWS_STORAGE_BUCKET_NAME"),
                    cloud_file
                )

    def upload_file(self, cloud_file: str, file_name: str):
        return self.c.upload_file(file_name, os.getenv("AWS_STORAGE_BUCKET_NAME"), cloud_file, ExtraArgs={"ACL": "public-read"})

    def get_bucket_url(self):
        return self.c.meta.endpoint_url
    

aws_access_key = os.getenv("AWS_ACCESS_KEY")
aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_storage_bucket = os.getenv("AWS_STORAGE_BUCKET_NAME", "alphadata-bucket")
aws_default_acl = os.getenv("AWS_DEFAULT_ACL", "public-read")


from boto3 import client

'''
AWS CONNECTION
'''

AWS_STORAGE_BUCKET_NAME = aws_storage_bucket
AWS_DEFAULT_ACL = aws_default_acl
AWS_BASE_URL = f"https://{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com/"
def s3Client():
    return client('s3',aws_access_key_id=aws_access_key,aws_secret_access_key=aws_secret_access_key)
