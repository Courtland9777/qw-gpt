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

from chromadb.api import API
from chromadb.api.models import Collection
import streamlit as st
import os

from streamlit.runtime.uploaded_file_manager import UploadedFile

from similarity_search import similarity_search
from langchain.document_loaders import PyPDFLoader
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma

from pathlib import Path
from typing import Optional, List

logging.basicConfig(level=logging.INFO)


def handle_pdf_upload(embeddings: HuggingFaceEmbeddings, text_splitter: RecursiveCharacterTextSplitter,
                      uploaded_pdf: UploadedFile, collection_name: str, chroma_client: API):
    """
    Handle PDF upload, process the text, and add it to the Chroma database.

    Args:
        embeddings (HuggingFaceEmbeddings): The Hugging Face embeddings model to use for similarity computation.
        text_splitter: A text splitting utility.
        uploaded_pdf: The uploaded PDF file.
        collection_name (str): The name of the collection in the Chroma database.
        chroma_client (API): The Chroma database client.

    Returns:
        None
    """

    directory_path = "app/src/source_documents"
    file_path = Path(f"{directory_path}/{uploaded_pdf.name}")
    if os.path.exists(file_path):
        st.write(f"File {uploaded_pdf.name} already exists.")
        return
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    with open(file_path, "wb") as file:
        file.write(uploaded_pdf.read())
        file.close()

    loader = PyPDFLoader(str(file_path))
    docs = loader.load_and_split(text_splitter)

    Chroma.from_documents(documents=docs, embedding=embeddings, collection_name=collection_name, client=chroma_client)

    st.write(f"File {uploaded_pdf.name} processed and added to the database!")


def handle_similarity_search(show_similarity: bool, query: str, k: int, chroma_client: API,
                             collection_name: str, embeddings: HuggingFaceEmbeddings) \
        -> Optional[List[str]]:
    """
    Perform a similarity search on the Chroma database using the given query and parameters.

    Args:
        show_similarity (bool): Whether to show similarity scores.
        query (str): The text query for the similarity search.
        k (int): The number of top results to retrieve.
        chroma_client (API): The Chroma database client.
        collection_name (str): The name of the collection in the Chroma database.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use for similarity calculation.

    Returns:
        List[Tuple[str, float]]: A list of tuples containing the matched document IDs and their similarity scores.
    """

    # Call the similarity search function
    return similarity_search(prompt=query,
                             show_similarity=show_similarity,
                             num_results=k,
                             chroma_client=chroma_client,
                             collection_name=collection_name,
                             embeddings=embeddings)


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


def handle_clear_database(chroma_client: API):
    """
    Clear the database by deleting all the entries in the specified Chroma collection.

    Args:

    Returns:
        None
    """

    try:
        logging.info('Clearing the database.')
        clear_directory(Path('app/src/source_documents'))
        chroma_client.reset()
        st.success('Database and source documents cleared.')
        logging.info('Successfully cleared the database and source documents.')

    except Exception as e:
        st.error(f'An error occurred: {e}')
        logging.error(f'An error occurred while clearing the database: {e}')


def handle_get_list_of_files():
    """
    Retrieve and display a list of all the files currently stored in the database.

    Args:

    Returns:
        List[str]: A list of file names.
    """

    directory_path = "app/src/source_documents"

    # Check if the directory exists
    if not os.path.exists(directory_path):
        st.warning(f"The directory {directory_path} does not exist.")
        return

    # List all PDF files in the directory
    file_names = [f for f in os.listdir(directory_path)
                  if os.path.isfile(os.path.join(directory_path, f)) and f.lower().endswith('.pdf')]

    # Display the list to the user
    if len(file_names) == 0:
        st.info("No files found in the directory.")
    else:
        st.info("List of files in the directory:")
        for file_name in file_names:
            st.write(file_name)
