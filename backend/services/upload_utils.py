"""Safe incremental file-upload reader enforcing strict size limits."""

from __future__ import annotations

from fastapi import UploadFile

from backend.core.config import MAX_UPLOAD_BYTES
from backend.core.exceptions import AppError

CHUNK_SIZE_BYTES = 1024 * 1024  # 1 MB


def read_upload_bytes_limited(
    file: UploadFile,
    max_bytes: int = MAX_UPLOAD_BYTES,
    chunk_size: int = CHUNK_SIZE_BYTES,
) -> bytes:
    """
    Read UploadFile incrementally in chunks and abort immediately if size exceeds max_bytes.
    Raises AppError(400 EMPTY_FILE) if 0 bytes or AppError(413 FILE_TOO_LARGE) on overflow.
    """
    buffer = bytearray()
    total = 0

    try:
        file.file.seek(0)
    except Exception:
        pass

    while True:
        chunk = file.file.read(chunk_size)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            buffer.clear()
            limit_mb = max_bytes // (1024 * 1024)
            raise AppError(
                status_code=413,
                code="FILE_TOO_LARGE",
                message=f"Uploaded file exceeds {limit_mb} MB limit.",
            )
        buffer.extend(chunk)

    if total == 0:
        raise AppError(
            status_code=400,
            code="EMPTY_FILE",
            message="Uploaded CSV file is empty.",
        )

    return bytes(buffer)
