from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class UploadRequest:
    upload_url: str
    object_key: str
    expires_in_seconds: int


class StorageAdapter(Protocol):
    async def create_upload(
        self,
        coach_id: str,
        filename: str,
        content_type: str,
    ) -> UploadRequest: ...


class FakeStorageAdapter:
    async def create_upload(
        self,
        coach_id: str,
        filename: str,
        content_type: str,
    ) -> UploadRequest:
        if not filename or not content_type:
            raise ValueError("A filename and content type are required.")
        object_key = f"fake/{coach_id}/{filename}"
        return UploadRequest(
            upload_url=f"https://storage.example.invalid/{object_key}",
            object_key=object_key,
            expires_in_seconds=300,
        )
