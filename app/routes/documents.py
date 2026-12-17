
from pathlib import Path
import shutil

from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File,
    Request,
)

from src.utils.config import DOCUMENTS_DIR

from app.schemas.document_schema import (
    IngestionResponse,
    DocumentResponse,
    UploadResponse,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


# --------------------------------------------------
# UPLOAD AND AUTOMATICALLY INGEST DOCUMENT
# --------------------------------------------------

@router.post("/upload", response_model=UploadResponse)
def upload_document(
    request: Request,
    file: UploadFile = File(...)
):

    # Sanitize the uploaded filename.
    original_name = (file.filename or "").replace("\\", "/")
    file_name = Path(original_name).name

    if not file_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    extension = Path(file_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    file_path = DOCUMENTS_DIR / file_name

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="A file with this name already exists."
        )

    try:

        # Step 1: Save uploaded file.
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Step 2: Automatically ingest this document.
        rag_service = request.app.state.rag_service

        result = rag_service.ingest_document(
            str(file_path)
        )

        return {
            "message": result["message"],
            "file_name": result["file_name"],
            "documents_processed": result["documents_processed"],
            "chunks_created": result["chunks_created"],
            "status": result["status"]
        }

    except HTTPException:
        raise

    except Exception as error:

        # Remove the newly saved file if ingestion fails.
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document upload/ingestion failed: {str(error)}"
        )

    finally:
        file.file.close()


# --------------------------------------------------
# MANUAL BULK INGESTION
# --------------------------------------------------

@router.post(
    "/ingest",
    response_model=IngestionResponse
)
def ingest_documents(request: Request):

    rag_service = request.app.state.rag_service

    try:

        return rag_service.ingest_documents()

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(error)}"
        )


# --------------------------------------------------
# LIST INDEXED DOCUMENTS
# --------------------------------------------------

@router.get(
    "",
    response_model=list[DocumentResponse]
)
def list_documents(request: Request):

    rag_service = request.app.state.rag_service

    try:

        return rag_service.list_documents()

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve documents: {str(error)}"
        )


# --------------------------------------------------
# LIST UPLOADED DOCUMENTS
# --------------------------------------------------

@router.get("/uploaded")
def list_uploaded_documents():

    files = [
        {
            "file_name": path.name,
            "file_type": path.suffix.lower()
        }
        for path in sorted(DOCUMENTS_DIR.iterdir())
        if path.is_file()
        and path.suffix.lower() in ALLOWED_EXTENSIONS
    ]

    return {
        "total_files": len(files),
        "files": files
    }
