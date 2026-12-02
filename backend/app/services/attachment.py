import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings


ALLOWED_TYPES = {
    "application/pdf": ("pdf", b"%PDF-"),
    "image/png": ("png", b"\x89PNG\r\n\x1a\n"),
    "image/jpeg": ("jpg", b"\xff\xd8\xff"),
}


def _validate_magic(content_type: str, content: bytes) -> str:
    allowed = ALLOWED_TYPES.get(content_type)
    if allowed is None:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Attachment type is not allowed",
        )
    extension, signature = allowed
    if not content.startswith(signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attachment content does not match its declared type",
        )
    return extension


async def save_attachment(ticket_number: str, upload: UploadFile) -> dict:
    content_type = (upload.content_type or "").lower()
    content = await upload.read(settings.attachment_max_bytes + 1)
    await upload.close()

    if len(content) > settings.attachment_max_bytes:
        raise HTTPException(
            status_code=413,
            detail="Attachment exceeds the maximum allowed size",
        )
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attachment is empty",
        )

    extension = _validate_magic(content_type, content)
    storage_root = settings.attachment_storage_dir.resolve()
    ticket_directory = storage_root / ticket_number
    try:
        storage_root.mkdir(parents=True, exist_ok=True)
        ticket_directory.mkdir(parents=True, exist_ok=True)
        if not ticket_directory.resolve().is_relative_to(storage_root):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid attachment storage path",
            )
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not prepare attachment storage",
        ) from exc

    stored_name = f"{uuid.uuid4().hex}.{extension}"
    stored_path = ticket_directory / stored_name
    try:
        stored_path.write_bytes(content)
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not store attachment",
        ) from exc

    original_name = (upload.filename or "attachment").strip()[:255]
    return {
        "attachment_original_name": original_name,
        "attachment_stored_name": stored_name,
        "attachment_content_type": content_type,
        "attachment_size": len(content),
        "attachment_path": str(stored_path),
    }


def remove_attachment(metadata: dict) -> None:
    path_value = metadata.get("attachment_path")
    if not path_value:
        return
    path = Path(path_value)
    storage_root = settings.attachment_storage_dir.resolve()
    try:
        resolved = path.resolve()
        resolved.relative_to(storage_root)
    except (OSError, ValueError):
        return
    try:
        resolved.unlink(missing_ok=True)
    except OSError:
        return
