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
import os
import uuid
from pathlib import Path
from typing import Optional, List, Iterator
import loaders

import pypdf
from chromadb import QueryResult, GetResult
from chromadb.api import API
from chromadb.api.models.Collection import Collection
from langchain.text_splitter import RecursiveCharacterTextSplitter
from streamlit.runtime.uploaded_file_manager import UploadedFile
from langchain.schema import Document


logging.basicConfig(level=logging.INFO)


def pypdf_parser(uploaded_file: UploadedFile) -> Iterator[Document]:
    """Parse the uploaded file and return a single Document with concatenated text from all pages."""

    # Use the uploaded_file directly since it's an instance of io.BytesIO
    pdf_reader = pypdf.PdfReader(uploaded_file)

    # Concatenate the text from all the pages
    full_text = ''.join(page.extract_text() for page in pdf_reader.pages)

    yield Document(
        page_content=full_text,
        metadata={"source": uploaded_file.name},
    )


def handle_pdf_upload(chunk_size: int, chunk_overlap: int,
                      uploaded_pdf: UploadedFile) -> str:
    """
    Handle PDF upload, process the text, and add it to the Chroma database.

    Args:
        chunk_size (int): The size (in characters) of each text chunk into which the PDF
            content will be split during processing. A larger chunk size may reduce
            processing time but may affect granularity.
        chunk_overlap (int): The number of characters that will overlap between adjacent
            text chunks. Overlapping can help capture context at chunk boundaries.
        uploaded_pdf (UploadedFile): The uploaded PDF file that you want to process and add
            to the Chroma database.

    Returns:
        None
    """

    ids = []
    document_texts = []
    document_metadatas = []

    splitter: RecursiveCharacterTextSplitter = loaders.load_recursive_text_splitter(chunk_size, chunk_overlap)
    docs: list[Document] = splitter.split_documents(pypdf_parser(uploaded_file=uploaded_pdf))

    chroma_collection: Collection = loaders.get_or_create_index_collection()

    for doc in docs:
        ids.append(str(uuid.uuid4()))
        document_texts.append(doc.page_content)
        document_metadatas.append(doc.metadata)

    chroma_collection.add(ids=ids, documents=document_texts, metadatas=document_metadatas)

    return f"File {uploaded_pdf.name} processed and added to the database!"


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

        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {source}\n\n"
        result_str += f"Content: {doc}\n"
        if show_similarity:
            result_str += f"Distance: {distance}\n\n"  # This line was added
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


def remove_directory_recursive(directory: Path):
    """
    Remove a directory and all its contents recursively.

    Args:
        directory (Path): The directory to remove.

    Returns:
        None
    """

    for child in directory.iterdir():
        if child.is_file():
            child.unlink()
        elif child.is_dir():
            remove_directory_recursive(child)
    directory.rmdir()


def clear_directory(directory_path: Path):
    """
    Clear the contents of a directory without deleting the directory itself.

    Args:
        directory_path (Path): The directory to clear.

    Returns:
        None
    """

    for item in directory_path.iterdir():
        if not item.name.startswith('.git'):
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                remove_directory_recursive(item)


def handle_clear_database() -> str:
    """
    Clear the database by deleting all the entries in the specified Chroma collection.

    Args:

    Returns:
        None
    """

    try:
        chroma_client = loaders.load_chroma_client()
        logging.debug('Clearing the database.')
        clear_directory(Path('app/src/source_documents'))
        chroma_client.reset()
        loaders.get_or_create_index_collection()
        logging.debug('Successfully cleared the database and source documents.')
        return 'Database and source documents cleared.'

    except Exception as e:
        logging.error(f'An error occurred while clearing the database: {e}')
        return f'An error occurred: {e}'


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
