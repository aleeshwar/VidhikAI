from fastapi import (
    APIRouter,
    UploadFile,
    File
)

import os

from rag.vectorstore import (
    create_uploaded_index
)

router = APIRouter()

UPLOAD_DIR = os.path.join(
    "data",
    "uploaded_docs"
)

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):

    file_path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    with open(
        file_path,
        "wb"
    ) as buffer:

        buffer.write(
            await file.read()
        )

    create_uploaded_index(
        file_path
    )

    return {
        "message": "Document uploaded and indexed successfully",
        "filename": file.filename
    }