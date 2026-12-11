# AWS Serverless S3 Event-Driven File Processor

An event-driven serverless prototype built with **Python (Boto3)**, **AWS Lambda**, **Amazon S3**, and **Amazon DynamoDB**. Whenever a file is uploaded to a designated S3 bucket, an event notification automatically invokes the Lambda function to extract file metadata (`ContentType`, `ETag`, size, timestamp) and index it into a DynamoDB table.

## Architecture Flow

```text
[Client Upload] ──▶ [Amazon S3 Bucket] ──(s3:ObjectCreated:*)──▶ [AWS Lambda (Python 3.12)] ──▶ [Amazon DynamoDB]
