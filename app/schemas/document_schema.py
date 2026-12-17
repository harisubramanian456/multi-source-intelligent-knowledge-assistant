
from pydantic import BaseModel


class IngestionResponse(BaseModel):
    message: str
    documents_processed: int
    chunks_created: int


class DocumentResponse(BaseModel):
    file_name: str
    chunks: int


class UploadResponse(BaseModel):
    message: str
    file_name: str
    documents_processed: int
    chunks_created: int
    status: str
