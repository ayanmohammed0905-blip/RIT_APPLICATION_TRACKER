"""File attachment upload, listing, and download endpoints for RTI applications."""

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.attachment import Attachment
from app.models.user import User, UserRole
from app.schemas.attachment import AttachmentRead
from app.services.application_service import ensure_application_access, get_application_or_404

router = APIRouter(tags=["Attachments"])

ALLOWED_EXTENSIONS: dict[str, set[str]] = {
    ".pdf": {"application/pdf"},
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
}

UPLOAD_CHUNK_SIZE = 1024 * 1024  # 1 MB


def _ensure_upload_access(application, current_user: User) -> None:
    """Allow citizen owner, assigned/department officer, or admin to attach files."""
    if current_user.role == UserRole.CITIZEN and application.citizen_id == current_user.id:
        return
    if current_user.role == UserRole.ADMIN:
        return
    if current_user.role == UserRole.OFFICER:
        if application.assigned_officer_id == current_user.id or (
            current_user.department_id is not None
            and application.department_id == current_user.department_id
        ):
            return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to upload attachments to this application",
    )


@router.post(
    "/applications/{application_id}/attachments",
    response_model=AttachmentRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_attachment(
    application_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Attachment:
    """Upload a supporting document or official reply attachment (max 10 MB)."""
    settings = get_settings()
    application = get_application_or_404(db, application_id)
    _ensure_upload_access(application, current_user)

    original_filename = Path(file.filename or "").name
    if not original_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing filename",
        )

    ext = Path(original_filename).suffix.lower()
    allowed_mimes = ALLOWED_EXTENSIONS.get(ext)
    content_type = (file.content_type or "").lower().split(";")[0].strip()

    if allowed_mimes is None or content_type not in allowed_mimes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Allowed types: PDF, PNG, JPG, JPEG, DOCX",
        )

    # Read file in chunks up to MAX_UPLOAD_SIZE_BYTES + 1 to enforce 10 MB cap safely.
    max_bytes = settings.MAX_UPLOAD_SIZE_BYTES
    chunks: list[bytes] = []
    total_size = 0

    while True:
        chunk = await file.read(UPLOAD_CHUNK_SIZE)
        if not chunk:
            break
        total_size += len(chunk)
        if total_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB",
            )
        chunks.append(chunk)

    if total_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    target_dir = Path(settings.UPLOAD_DIR) / str(application.id)
    target_dir.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex}{ext}"
    stored_path = (target_dir / stored_filename).resolve()

    stored_path.write_bytes(b"".join(chunks))

    attachment = Attachment(
        application_id=application.id,
        uploaded_by=current_user.id,
        original_filename=original_filename,
        stored_path=str(stored_path),
        content_type=content_type,
        file_size=total_size,
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


@router.get(
    "/applications/{application_id}/attachments",
    response_model=list[AttachmentRead],
)
def list_attachments(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Attachment]:
    """List attachment metadata for an RTI application with role-based access control."""
    application = get_application_or_404(db, application_id)
    ensure_application_access(application, current_user)

    stmt = (
        select(Attachment)
        .where(Attachment.application_id == application.id)
        .order_by(Attachment.created_at.asc(), Attachment.id.asc())
    )
    return list(db.scalars(stmt).all())


@router.get("/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    """Download an attachment after verifying application-level authorization."""
    attachment = (
        db.query(Attachment)
        .options(joinedload(Attachment.application))
        .filter(Attachment.id == attachment_id)
        .first()
    )
    if attachment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    ensure_application_access(attachment.application, current_user)

    file_path = Path(attachment.stored_path)
    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored file not found on disk",
        )

    return FileResponse(
        path=str(file_path),
        media_type=attachment.content_type,
        filename=attachment.original_filename,
    )
