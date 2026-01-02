import json
import boto3
from PIL import Image, UnidentifiedImageError
import io
import logging
import os
import urllib.parse

# Set up logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client('s3')

# Destination bucket must be provided via environment variable
OUTPUT_BUCKET = os.environ['OUTPUT_BUCKET']

def lambda_handler(event, context):
    processed_count = 0
    failed_count = 0

    logger.info(f"Received event: {json.dumps(event)}")

    for record in event['Records']:
        try:
            input_bucket = record['s3']['bucket']['name']

            raw_key = record['s3']['object']['key']
            key = urllib.parse.unquote_plus(raw_key)

            logger.info(f"Processing object: {key}")

            # Skip folder placeholders
            if not key or key.endswith('/'):
                logger.info(f"Skipping invalid or folder key: {key}")
                continue

            response = s3.get_object(Bucket=input_bucket, Key=key)
            image_data = response['Body'].read()

            if not image_data:
                logger.warning(f"Empty object detected: {key}")
                failed_count += 1
                continue

            try:
                image = Image.open(io.BytesIO(image_data))
                image.verify()
                image = Image.open(io.BytesIO(image_data))
            except UnidentifiedImageError:
                logger.error(f"Unsupported image format: {key}")
                failed_count += 1
                continue
            except Exception as img_error:
                logger.error(f"Corrupted image {key}: {str(img_error)}")
                failed_count += 1
                continue

            # Resize while preserving aspect ratio
            image.thumbnail((128, 128))
            buffer = io.BytesIO()
            save_format = image.format if image.format else 'JPEG'
            image.save(buffer, format=save_format)
            buffer.seek(0)

            s3.put_object(
                Bucket=OUTPUT_BUCKET,
                Key=key,
                Body=buffer,
                ContentType=response.get('ContentType', 'image/jpeg'),
                Metadata={'processing-status': 'success'}
            )

            logger.info(f"Successfully processed: {key}")
            processed_count += 1

        except s3.exceptions.NoSuchKey:
            logger.warning(f"Object no longer exists: {key}")
            failed_count += 1
        except Exception as e:
            logger.error(f"Unexpected error for {key}: {str(e)}")
            failed_count += 1

    logger.info(
        f"Batch completed — processed: {processed_count}, failed/skipped: {failed_count}"
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "processed": processed_count,
            "failed": failed_count
        })
    }
