import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from typing import List, Optional
from chromadb import QueryResult

from user_interaction_handlers import (handle_pdf_upload, remove_file_from_db, handle_get_list_of_file_names,
                                       handle_similarity_search)

app = FastAPI()


@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    result: str = handle_pdf_upload(files)
    return {"message": result}


@app.delete("/api/files/{filename}")
async def delete_file(filename: str):
    result: str = remove_file_from_db(filename)
    return {"message": result}


@app.get("/api/search")
async def search(query: str, k: Optional[int] = 5) -> Optional[QueryResult]:
    if not query:
        raise HTTPException(status_code=400, detail="Query parameter is required")
    result: QueryResult | None = handle_similarity_search(query, k)
    return result


@app.get("/api/file_names")
async def list_file_names():
    return {"message": handle_get_list_of_file_names()}


if __name__ == "__main__":
    ph = "True"
    ## uvicorn.run("qw_gpt_api:app", host="127.0.0.1", port=8507)
