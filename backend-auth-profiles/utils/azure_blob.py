# Azure Blob Storage Service 
# https://docs.microsoft.com/en-us/azure/storage/blobs/storage-quickstart-blobs-python

from azure.storage.blob import BlobServiceClient, ContentSettings
from server.settings import AZURE

class AzureBlob:
    # Initialize Azure Blob Storage
    def __init__(self):
        account_url = f"https://{AZURE.STORAGE_ACCOUNT_NAME}.blob.core.windows.net"
        self.blob_service_client = BlobServiceClient(account_url=account_url, credential=AZURE.STORAGE_ACCOUNT_KEY)
        self.container_name = AZURE.CONTAINER_NAME
        self.container_client = self.blob_service_client.get_container_client(self.container_name)

    # Upload File to Azure Blob Storage
    def upload_file(self, file_data, file_name):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        blob_client.upload_blob(file_data)

    # Upload Audio File to Azure Blob Storage
    def upload_audio_file(self, file_data, file_name):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        blob_client.upload_blob(file_data, content_settings=ContentSettings(content_type="audio/mp3"))

    # Upload Video File to Azure Blob Storage
    def upload_video_file(self, file_data, file_name):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        blob_client.upload_blob(file_data, content_settings=ContentSettings(content_type="video/mp4"))

    # Download File from Azure Blob Storage
    def download_file(self, file_name: str):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        return blob_client.download_blob().readall()

    # Delete File from Azure Blob Storage
    def delete_file(self, file_name: str):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        blob_client.delete_blob()

    # Get File URL from Azure Blob Storage
    def get_blob_url(self, file_name: str):
        blob_client = self.container_client.get_blob_client(blob=file_name)
        return blob_client.url
