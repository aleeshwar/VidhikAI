import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.query import router as query_router
from routes.upload import router as upload_router
from routes.documents import router as document_router

app = FastAPI(title="Vidhik AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(query_router)
app.include_router(upload_router)
app.include_router(document_router)

@app.get("/")
def home():
    return {"message": "Vidhik AI Backend Running"}

# Add this block to handle the Cloud Run execution
if __name__ == "__main__":
    # Cloud Run injects the PORT environment variable dynamically
    port = int(os.environ.get("PORT", 8080))
    # host="0.0.0.0" is required so it binds to all network interfaces
    uvicorn.run(" backend.app:app", host="0.0.0.0", port=port)
