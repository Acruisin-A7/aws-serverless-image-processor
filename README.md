# Serverless Image Processing Pipeline (AWS)

## Overview
This project implements an event-driven, serverless image processing pipeline using AWS S3 and AWS Lambda.  
When an image is uploaded to an S3 source bucket, an S3 ObjectCreated event automatically triggers a Lambda function that validates, processes, and generates a resized thumbnail in a separate destination bucket.

## Architecture
![Architecture](Architecture.png)

## AWS Services Used
- Amazon S3 (source and destination buckets)
- AWS Lambda (image processing)
- AWS IAM (least-privilege permissions)
- Amazon CloudWatch (logging and monitoring)

## How It Works
1. User uploads an image to the source S3 bucket
2. S3 emits an ObjectCreated event
3. Lambda is triggered with event metadata
4. Lambda:
   - Safely decodes object keys
   - Validates image format
   - Handles corrupted or unsupported files
   - Generates a thumbnail
5. Thumbnail is stored in the destination bucket
6. Execution logs are written to CloudWatch

## Security Considerations
- Lambda execution role follows the principle of least privilege
- Custom IAM policy restricts access to specific S3 buckets only
- No wildcard permissions are used

## Cost Optimization
- Fully serverless architecture (no always-on resources)
- S3 lifecycle rules automatically delete objects after 30 days
- Lambda memory tuned for performance vs cost

## Error Handling & Observability
- Handles invalid files, empty uploads, and race conditions
- Structured logging for debugging and monitoring
- Batch-safe processing for multiple S3 events

## Possible Improvements
- Multiple thumbnail sizes
- Dead-letter queue for failed events
- Infrastructure-as-Code using AWS SAM or CDK

## Author
Arun Assadh
