import boto3
import os
from botocore.exceptions import ClientError
import json
from dotenv import load_dotenv

load_dotenv()

class AWSManager:
    def __init__(self):
        self.aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
        self.aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.bucket_name = os.getenv('S3_BUCKET_NAME')
        
        if not self.aws_access_key or not self.aws_secret_key:
            raise Exception("AWS credentials not found in .env file")
        
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=self.aws_access_key,
            aws_secret_access_key=self.aws_secret_key,
            region_name=self.region
        )
        
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Create S3 bucket if it doesn't exist"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            print(f"Bucket {self.bucket_name} already exists")
        except ClientError:
            try:
                if self.region == 'us-east-1':
                    self.s3_client.create_bucket(Bucket=self.bucket_name)
                else:
                    self.s3_client.create_bucket(
                        Bucket=self.bucket_name,
                        CreateBucketConfiguration={'LocationConstraint': self.region}
                    )
                print(f"Bucket {self.bucket_name} created successfully")
            except ClientError as e:
                raise Exception(f"Failed to create bucket: {str(e)}")
    
    def upload_encrypted_data(self, encrypted_data, object_key, metadata=None):
        """
        Upload encrypted data to S3
        encrypted_data should be the result from crypto_manager.encrypt_data()
        """
        try:
            # Convert encrypted data to JSON string
            data_to_upload = json.dumps(encrypted_data)
            
            # Prepare metadata
            upload_metadata = {'hybrid-encrypted': 'true'}
            if metadata:
                upload_metadata.update(metadata)
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=data_to_upload,
                Metadata=upload_metadata,
                ContentType='application/json'
            )
            
            print(f"Successfully uploaded encrypted data to s3://{self.bucket_name}/{object_key}")
            return True
            
        except Exception as e:
            print(f"Upload failed: {str(e)}")
            return False
    
    def download_encrypted_data(self, object_key):
        """
        Download and return encrypted data from S3
        """
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            
            encrypted_data_json = response['Body'].read().decode('utf-8')
            encrypted_data = json.loads(encrypted_data_json)
            
            print(f"Successfully downloaded encrypted data from s3://{self.bucket_name}/{object_key}")
            return encrypted_data
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                print(f"Object {object_key} not found in bucket {self.bucket_name}")
            else:
                print(f"Download failed: {str(e)}")
            return None
    
    def list_encrypted_files(self, prefix=""):
        """
        List all encrypted files in the bucket
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified']
                    })
            
            return files
            
        except Exception as e:
            print(f"Failed to list files: {str(e)}")
            return []
    
    def delete_file(self, object_key):
        """
        Delete a file from S3
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            print(f"Successfully deleted s3://{self.bucket_name}/{object_key}")
            return True
        except Exception as e:
            print(f"Delete failed: {str(e)}")
            return False

    def get_file_metadata(self, object_key):
        """
        Get metadata of a file in S3
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            return response.get('Metadata', {})
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                print(f"Object {object_key} not found in bucket {self.bucket_name}")
            else:
                print(f"Failed to get metadata for {object_key}: {str(e)}")
            return None