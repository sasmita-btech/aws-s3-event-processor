import json
import os
import urllib.parse
from datetime import datetime, timezone
import boto3
from botocore.exceptions import ClientError

# Initialize AWS SDK clients outside the handler for connection reuse
s3_client = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

# Target DynamoDB table configured via Lambda Environment Variable
TABLE_NAME = os.environ.get("METADATA_TABLE_NAME", "S3FileMetadataLog")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Triggered automatically when an object is uploaded to an S3 bucket.
    Extracts object metadata and logs a structured record into DynamoDB.
    """
    processed_records = []

    for record in event.get("Records", []):
        bucket_name = record["s3"]["bucket"]["name"]
        # S3 keys in event payloads are URL-encoded (e.g., spaces become '+')
        object_key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        object_size = record["s3"]["object"].get("size", 0)
        event_time = record.get("eventTime", datetime.now(timezone.utc).isoformat())

        try:
            # Fetch additional object metadata (Content-Type, ETag) from S3
            head_response = s3_client.head_object(Bucket=bucket_name, Key=object_key)
            content_type = head_response.get("ContentType", "application/octet-stream")
            etag = head_response.get("ETag", "").strip('"')

            # Prepare item for DynamoDB
            item = {
                "FileKey": object_key,
                "BucketName": bucket_name,
                "FileSizeBytes": object_size,
                "ContentType": content_type,
                "ETag": etag,
                "ProcessedAt": event_time,
                "Status": "INDEXED"
            }

            # Write metadata record to DynamoDB
            table.put_item(Item=item)
            processed_records.append(object_key)
            print(f"Successfully indexed s3://{bucket_name}/{object_key}")

        except ClientError as e:
            error_msg = e.response["Error"]["Message"]
            print(f"AWS ClientError processing {object_key}: {error_msg}")
            raise e

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "S3 event processing complete",
            "processed_files": processed_records
        })
    }
