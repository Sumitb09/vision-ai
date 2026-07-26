"""Local and S3-compatible file storage abstraction with signed URL support."""

from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import settings


class FileStorage(ABC):
    """Storage port for durable user-uploaded artifacts."""

    @abstractmethod
    def put(self, key: str, content: bytes, content_type: str) -> None: ...
    @abstractmethod
    def get(self, key: str) -> bytes: ...
    @abstractmethod
    def delete(self, key: str) -> None: ...
    @abstractmethod
    def signed_url(self, key: str, expires_seconds: int = 3600) -> str: ...


class LocalFileStorage(FileStorage):
    """Filesystem-backed storage intended for local and development environments."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = (root or Path(settings.storage_local_path)).resolve()

    def _path(self, key: str) -> Path:
        path = (self._root / key).resolve()
        if self._root not in path.parents:
            raise ValueError("Storage key escapes local storage root.")
        return path

    def put(self, key: str, content: bytes, content_type: str) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def get(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)

    def signed_url(self, key: str, expires_seconds: int = 3600) -> str:
        return f"/api/v1/storage/{key}?expires_in={expires_seconds}"


class S3FileStorage(FileStorage):
    """S3-compatible storage implementation using boto3."""

    def __init__(self) -> None:
        if not settings.s3_bucket:
            raise ValueError("S3_BUCKET is required for S3 storage.")
        import boto3

        self._bucket = settings.s3_bucket
        self._client = boto3.client(
            "s3", region_name=settings.s3_region, endpoint_url=settings.s3_endpoint_url
        )

    def put(self, key: str, content: bytes, content_type: str) -> None:
        self._client.put_object(
            Bucket=self._bucket, Key=key, Body=content, ContentType=content_type
        )

    def get(self, key: str) -> bytes:
        return self._client.get_object(Bucket=self._bucket, Key=key)["Body"].read()

    def delete(self, key: str) -> None:
        self._client.delete_object(Bucket=self._bucket, Key=key)

    def signed_url(self, key: str, expires_seconds: int = 3600) -> str:
        return self._client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": key},
            ExpiresIn=expires_seconds,
        )


def get_storage() -> FileStorage:
    """Build the configured storage adapter."""
    return (
        S3FileStorage()
        if settings.storage_backend.lower() == "s3"
        else LocalFileStorage()
    )
