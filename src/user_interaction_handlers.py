"""
Handles for Query Writer GPT Web API

This module provides a set of handler functions for
    managing user interactions in the Query Writer GPT application.
It includes handlers for:
- Uploading and processing PDF files.
- Clearing the existing database.
- Performing similarity searches.
- User confirmation for various actions.

Dependencies:
- logging: For logging information and errors.
- similarity_search: For similarity search functionalities.
- langchain.vectorstores: For vector storage utilities.
- langchain.document_loaders: For document loading utilities.
- langchain.embeddings: For text embeddings.

"""

import os
import logging
import uuid
from typing import Optional, List, Iterator

import pypdf
import chromadb
from chromadb.api import API
from chromadb import QueryResult, GetResult
from chromadb.api.models.Collection import Collection
from fastapi import UploadFile
from langchain.schema import Document
import concurrent.futures

logging.basicConfig(level=logging.INFO)


def load_chroma_client() -> API:
    """
    Load the Chroma API client without Streamlit caching.
    """
    host = os.getenv("CHROMA_HOST", "localhost")
    port = os.getenv("CHROMA_PORT", "8000")
    try:
        return chromadb.HttpClient(host=host, port=port)
    except Exception as e:
        logging.error(f"Failed to connect to Chroma API: {e}")
        raise


def get_or_create_index_collection(collection_name: str = "index") -> Collection:
    """
    Load or create the Index collection without Streamlit caching.
    """
    if not isinstance(collection_name, str) or not collection_name.strip():
        raise ValueError("Invalid collection_name. It must be a non-empty string.")

    client: API = load_chroma_client()
    logging.debug(f"Executing get_or_create_index_collection for collection: {collection_name}")

    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception as e:
        logging.exception(f"Error occurred while getting or creating the collection: {e}")
        raise


def pypdf_parser(uploaded_file: UploadFile) -> Iterator[Document]:
    """
    Parse the uploaded file and return a single Document with concatenated text from all pages.

    Args:
        uploaded_file (UploadFile): The uploaded PDF file that you want to parse.

    Yields:
        Document: A Document object containing the extracted text from each page of the PDF.

    Returns:
        None
    """

    try:
        pages = pypdf.PdfReader(uploaded_file.file).pages
    except Exception as e:
        logging.exception(f"Error parsing PDF file: {str(e)}")
        return

    for page in pages:
        yield Document(
            page_content=page.extract_text(),
            metadata={"source": uploaded_file.filename, "page": page.page_number},
        )


def process_pdfs(uploaded_pdfs: List[UploadFile]) -> List[str]:
    ids = []
    document_texts = []
    document_metadatas = []

    chroma_collection: Collection = get_or_create_index_collection()

    for uploaded_pdf in uploaded_pdfs:
        for doc in pypdf_parser(uploaded_file=uploaded_pdf):
            ids.append(str(uuid.uuid4()))
            document_texts.append(doc.page_content)
            document_metadatas.append(doc.metadata)

    chroma_collection.add(ids=ids, documents=document_texts, metadatas=document_metadatas)

    return [pdf.filename for pdf in uploaded_pdfs]


def handle_pdf_upload(uploaded_pdfs: List[UploadFile]) -> str:
    """
    Handle PDF uploads, process the text, and add them to the Chroma database.

    Args:
        uploaded_pdfs (List[UploadFile]): A list of uploaded PDF files that you want to process and add
            to the Chroma database.

    Returns:
        str: A message indicating the processed files.
    """
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # Split the list into smaller chunks if needed
        chunk_size = 10
        results = []
        for i in range(0, len(uploaded_pdfs), chunk_size):
            chunk = uploaded_pdfs[i:i + chunk_size]
            future = executor.submit(process_pdfs, chunk)
            results.append(future)

        processed_files = [res.result() for res in concurrent.futures.as_completed(results)]
        flattened_files = [item for sublist in processed_files for item in sublist]

        return f"{', '.join(flattened_files)} processed and added to the database!"


def format_query_results(query_results: QueryResult, show_similarity: bool) -> List[str]:
    """Format the search results for improved readability."""

    # Safely retrieve documents, metadatas, and distances, and default to empty lists if they're not provided
    documents = query_results.get('documents', [[]])[0]
    metadatas = query_results.get('metadatas', [[]])[0]
    distances = query_results.get('distances', [[]])[0]

    # Check for mismatched lengths
    if not (len(documents) == len(metadatas) == len(distances)):
        raise ValueError("Mismatched lengths for documents, metadatas, and distances lists in query_results.")

    results = []
    for i, (doc, metadata, distance) in enumerate(zip(query_results['documents'][0],
                                                      query_results['metadatas'][0],
                                                      query_results['distances'][0]), start=1):
        source = metadata.get('source', 'Unknown Source')
        page_number = metadata.get("page")

        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {source}\n\n"
        result_str += f"Page: {page_number}\n\n"
        result_str += f"Content: {doc}\n"
        if show_similarity:
            result_str += f"Distance: {distance}\n\n"
        results.append(result_str)

    return results


def handle_similarity_search(query: str, k: int) -> Optional[QueryResult]:
    """
    Perform a similarity search on the Chroma database using the given query and parameters.

    Args:
        query (str): The text query for the similarity search.
        k (int): The number of top results to retrieve.

    Returns:
        Optional[List[str]]: A list of top matching results as strings, or None if no results are found.
    """

    if not query:
        raise ValueError("Invalid query. It must be a non-empty string.")
    if k < 1:
        raise ValueError("Invalid value for k. It must be greater than or equal to 1.")

    try:
        chroma_collection: Collection = get_or_create_index_collection()
        query_results: QueryResult = chroma_collection.query(query_texts=query, n_results=k)

        if not query_results:
            logging.info(f"No results found for query: {query}")
            return None
        return query_results
    except Exception as e:
        logging.error(f"Error during similarity search: {str(e)}")
        return None


def remove_file_from_db(file_name: str) -> str:
    try:
        if file_name == "":
            return "File name is empty."
        chroma_collection: Collection = get_or_create_index_collection()
        chroma_collection.delete(where={"source": file_name})
        return f"{file_name} removed from database."
    except Exception as e:
        logging.error(f"Error during file removal: {str(e)}")
        return "Error during file removal."


def handle_get_list_of_file_names() -> set[str] | None:
    """
    Retrieve and return a set of file names currently stored in the database.

    Returns:
        set[str] | None: A set of file names if successful, or None on error.

    Raises:
        OSError: If an error occurs while retrieving the list of files.
    """

    try:
        chroma_collection: Collection = get_or_create_index_collection()
        get_result: GetResult = chroma_collection.get(
            include=["metadatas"]
        )

        return {metadata['source'] for metadata in get_result['metadatas']}

    except OSError as e:
        logging.error(f"Error occurred while retrieving the list of files: {e}")
        return None
