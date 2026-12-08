
import io
import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status
)

from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from pypdf import PdfReader
from docx import Document as WordDocument

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.db.models import User, Document

from app.schemas.document import (
    DocumentResponse,
    DocumentDetailResponse
)


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "uploads" / "user_documents"

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


def extract_text(file_bytes: bytes, extension: str) -> str:

    if extension == ".pdf":
        reader = PdfReader(io.BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError("Password-protected PDF files are not supported.")

        if len(reader.pages) > 200:
            raise ValueError("PDF files cannot contain more than 200 pages.")

        text_parts = []

        for page in reader.pages:
            text_parts.append(page.extract_text() or "")

        return "\n".join(text_parts).strip()

    if extension == ".docx":
        document = WordDocument(io.BytesIO(file_bytes))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs).strip()

    if extension == ".txt":
        try:
            return file_bytes.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            return file_bytes.decode("latin-1").strip()

    raise ValueError("Unsupported file format.")


@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    original_filename = Path(file.filename or "").name

    extension = Path(original_filename).suffix.lower()

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid file."
        )

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported."
        )

    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The selected file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 10 MB."
        )

    try:
        extracted_text = extract_text(file_bytes, extension)

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read the document: {error}"
        )

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in this document."
        )

    user_directory = UPLOAD_DIR / str(current_user.id)
    user_directory.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = user_directory / stored_filename

    try:
        file_path.write_bytes(file_bytes)

        new_document = Document(
            user_id=current_user.id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            storage_path=str(file_path),
            file_type=extension.lstrip("."),
            file_size=len(file_bytes),
            extracted_text=extracted_text
        )

        db.add(new_document)
        db.commit()
        db.refresh(new_document)

        return new_document

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save the uploaded document."
        )


@router.get(
    "",
    response_model=list[DocumentResponse]
)
def get_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    documents = db.scalars(
        select(Document)
        .where(Document.user_id == current_user.id)
        .order_by(Document.created_at.desc())
    ).all()

    return documents


@router.get(
    "/{document_id}",
    response_model=DocumentDetailResponse
)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document.storage_path)

    db.delete(document)
    db.commit()

    if file_path.exists():
        file_path.unlink()

    return Response(status_code=204)
