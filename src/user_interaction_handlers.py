"""
Handles for Query Writer GPT Web UI

This module provides a set of handler functions for
    managing user interactions in the Query Writer GPT Streamlit application.
It includes handlers for:
- Uploading and processing PDF files.
- Clearing the existing database.
- Performing similarity searches.
- User confirmation for various actions.

Dependencies:
- logging: For logging information and errors.
- streamlit: For creating the web UI and managing state.
- similarity_search: For similarity search functionalities.
- langchain.vectorstores: For vector storage utilities.
- langchain.document_loaders: For document loading utilities.
- langchain.embeddings: For text embeddings.

"""

import logging
import uuid
from typing import Optional, List, Iterator
import loaders

import pypdf
from chromadb import QueryResult, GetResult
from chromadb.api.models.Collection import Collection
from streamlit.runtime.uploaded_file_manager import UploadedFile
from langchain.schema import Document
import concurrent.futures

logging.basicConfig(level=logging.INFO)


def pypdf_parser(uploaded_file: UploadedFile) -> Iterator[Document]:
    """
    Parse the uploaded file and return a single Document with concatenated text from all pages.

    Args:
        uploaded_file (UploadedFile): The uploaded PDF file that you want to parse.

    Yields:
        Document: A Document object containing the extracted text from each page of the PDF.

    Returns:
        None
    """

    try:
        pages = pypdf.PdfReader(uploaded_file).pages
    except Exception as e:
        logging.exception(f"Error parsing PDF file: {str(e)}")
        return

    for page in pages:
        yield Document(
            page_content=page.extract_text(),
            metadata={"source": uploaded_file.name, "page": page.page_number},
        )


def process_pdfs(uploaded_pdfs: List[UploadedFile]) -> List[str]:
    ids = []
    document_texts = []
    document_metadatas = []

    chroma_collection: Collection = loaders.get_or_create_index_collection()

    for uploaded_pdf in uploaded_pdfs:
        for doc in pypdf_parser(uploaded_file=uploaded_pdf):
            ids.append(str(uuid.uuid4()))
            document_texts.append(doc.page_content)
            document_metadatas.append(doc.metadata)

    chroma_collection.add(ids=ids, documents=document_texts, metadatas=document_metadatas)

    return [pdf.name for pdf in uploaded_pdfs]


def handle_pdf_upload(uploaded_pdfs: List[UploadedFile]) -> str:
    """
    Handle PDF uploads, process the text, and add them to the Chroma database.

    Args:
        uploaded_pdfs (List[UploadedFile]): A list of uploaded PDF files that you want to process and add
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


def handle_similarity_search(show_similarity: bool, query: str, k: int) -> Optional[List[str]]:
    """
    Perform a similarity search on the Chroma database using the given query and parameters.

    Args:
        show_similarity (bool): Whether to show similarity scores.
        query (str): The text query for the similarity search.
        k (int): The number of top results to retrieve.

    Returns:
        Optional[List[str]]: A list of top matching results as strings, or None if no results are found.
    """

    try:
        chroma_collection: Collection = loaders.get_or_create_index_collection()
        query_results: QueryResult = chroma_collection.query(query_texts=query, n_results=k)

        if not query_results:
            logging.info(f"No results found for query: {query}")
            return
        return format_query_results(query_results, show_similarity)
    except Exception as e:
        logging.error(f"Error during similarity search: {str(e)}")
        return


def remove_file_from_db(file_name: str) -> str:
    try:
        if file_name == "":
            return "File name is empty."
        chroma_collection: Collection = loaders.get_or_create_index_collection()
        chroma_collection.delete(where={"source": file_name})
        return f"{file_name} removed from database."
    except Exception as e:
        logging.error(f"Error during file removal: {str(e)}")
        return "Error during file removal."


def handle_get_list_of_files() -> set[str] | None:
    """
    Retrieve and return a set of file names currently stored in the database.

    Returns:
        set[str] | None: A set of file names if successful, or None on error.

    Raises:
        OSError: If an error occurs while retrieving the list of files.
    """

    try:
        chroma_collection: Collection = loaders.get_or_create_index_collection()
        get_result: GetResult = chroma_collection.get(
            include=["metadatas"]
        )

        return {metadata['source'] for metadata in get_result['metadatas']}

    except OSError as e:
        logging.error(f"Error occurred while retrieving the list of files: {e}")
        return None
