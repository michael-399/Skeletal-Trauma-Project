from io import BytesIO
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from db.config import settings


def get_s3_client(endpoint_url: str | None = None):
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url or settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
        ),
    )


def ensure_bucket_exists(bucket_name: str | None = None) -> str:
    target_bucket = bucket_name or settings.s3_bucket
    s3 = get_s3_client()
    try:
        s3.head_bucket(Bucket=target_bucket)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("404", "400", "NoSuchBucket", "NotFound"):
            params: dict[str, Any] = {"Bucket": target_bucket}
            # AWS S3 rejects LocationConstraint='us-east-1'; MinIO usually ignores or accepts region
            if settings.s3_region and settings.s3_region != "us-east-1":
                params["CreateBucketConfiguration"] = {
                    "LocationConstraint": settings.s3_region
                }
            s3.create_bucket(**params)
        else:
            raise
    return target_bucket


def upload_bytes(
    *,
    object_key: str,
    data: bytes,
    content_type: str = "application/octet-stream",
    bucket_name: str | None = None,
) -> tuple[str, str]:
    bucket = ensure_bucket_exists(bucket_name)
    s3 = get_s3_client()
    s3.put_object(
        Bucket=bucket,
        Key=object_key,
        Body=BytesIO(data),
        ContentType=content_type,
    )
    return bucket, object_key


def list_objects(
    *,
    prefix: str = "",
    bucket_name: str | None = None,
) -> list[str]:
    bucket = bucket_name or settings.s3_bucket
    s3 = get_s3_client()
    paginator = s3.get_paginator("list_objects_v2")
    keys: list[str] = []
    try:
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                key = obj.get("Key")
                if key and not key.endswith("/"):
                    keys.append(key)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("404", "NoSuchBucket"):
            return []
        raise
    return keys


def generate_presigned_get_url(
    *,
    object_key: str,
    bucket_name: str | None = None,
    expires_in: int = 900,
) -> str:
    bucket = bucket_name or settings.s3_bucket
    s3 = get_s3_client(settings.s3_public_endpoint_url)
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": object_key},
        ExpiresIn=expires_in,
    )


def delete_object(*, object_key: str, bucket_name: str | None = None) -> None:
    bucket = bucket_name or settings.s3_bucket
    s3 = get_s3_client()
    try:
        s3.delete_object(Bucket=bucket, Key=object_key)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code not in ("404", "NoSuchBucket", "NoSuchKey"):
            raise