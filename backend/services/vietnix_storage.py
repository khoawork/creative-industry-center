import mimetypes
from uuid import uuid4

import boto3
from botocore.client import Config as BotoConfig
from flask import current_app

from utils.error import APIException, InternalServerError


def _normalize_endpoint(endpoint: str) -> str:
    endpoint = (endpoint or "").strip().rstrip("/")
    if endpoint and not endpoint.startswith(("http://", "https://")):
        endpoint = f"https://{endpoint}"
    return endpoint


def _guess_content_type(filename: str, resource_type: str) -> str:
    if filename:
        guessed, _ = mimetypes.guess_type(filename)
        if guessed:
            return guessed
    if resource_type == "raw":
        return "application/pdf"
    if resource_type == "video":
        return "video/mp4"
    return "application/octet-stream"


def upload(file, folder="awards", resource_type="image", public_id=None, content_type=None):
    """Upload file lên Vietnix Object Storage (S3-compatible) và trả về URL công khai."""
    config = current_app.config

    access_key = config.get("VIETNIX_OBJECT_STORAGE_ACCESSKEY")
    secret_key = config.get("VIETNIX_OBJECT_STORAGE_SECRETKEY")
    endpoint_url = _normalize_endpoint(config.get("VIETNIX_OBJECT_STORAGE_ENDPOINT"))
    bucket = (config.get("VIETNIX_OBJECT_STORAGE_BUCKET") or "").strip()
    region = (config.get("VIETNIX_OBJECT_STORAGE_REGION") or "us-east-1").strip()
    public_base_url = (config.get("VIETNIX_OBJECT_STORAGE_PUBLIC_URL") or "").strip().rstrip("/")

    if not all([access_key, secret_key, endpoint_url, bucket]):
        raise InternalServerError("Chưa cấu hình đầy đủ Vietnix Object Storage.")

    filename = getattr(file, "filename", None) or getattr(file, "name", "") or ""
    ext = ""
    if "." in filename:
        ext = filename.rsplit(".", 1)[-1].lower()

    if public_id:
        object_key = public_id.lstrip("/")
        if ext and "." not in object_key.rsplit("/", 1)[-1]:
            object_key = f"{object_key}.{ext}"
    else:
        suffix = f".{ext}" if ext else ""
        clean_folder = (folder or "uploads").strip("/")
        object_key = f"{clean_folder}/{uuid4().hex}{suffix}"

    resolved_content_type = content_type or _guess_content_type(filename, resource_type)

    try:
        s3_client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
            config=BotoConfig(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
                connect_timeout=15,
                read_timeout=120 if resource_type == "video" else 45,
            ),
        )

        if hasattr(file, "seek"):
            file.seek(0)

        s3_client.upload_fileobj(
            file,
            bucket,
            object_key,
            ExtraArgs={
                "ACL": "public-read",
                "ContentType": resolved_content_type,
            },
        )

        if public_base_url:
            return f"{public_base_url}/{object_key}"
        return f"{endpoint_url}/{bucket}/{object_key}"

    except Exception as error:
        current_app.logger.exception("Upload file lên Vietnix Object Storage thất bại.")
        raise APIException(
            message="Không thể upload file lên Vietnix Object Storage. Vui lòng thử lại.",
            status_code=502,
            error_code="UPLOAD_FAILED",
        ) from error
